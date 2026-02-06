import sys
import copy
from collections import deque

from crossword import *


class CrosswordCreator():

    def __init__(self, crossword):
        """
        Create new CSP crossword generate.
        """
        self.crossword = crossword
        self.domains = {
            var: self.crossword.words.copy()
            for var in self.crossword.variables
        }

    def letter_grid(self, assignment):
        """
        Return 2D array representing a given assignment.
        """
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        """
        Print crossword assignment to the terminal.
        """
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        """
        Save crossword assignment to an image file.
        """
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)

        # Create a blank canvas
        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size,
             self.crossword.height * cell_size),
            "black"
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):

                rect = [
                    (j * cell_size + cell_border,
                     i * cell_size + cell_border),
                    ((j + 1) * cell_size - cell_border,
                     (i + 1) * cell_size - cell_border)
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        _, _, w, h = draw.textbbox((0, 0), letters[i][j], font=font)
                        draw.text(
                            (rect[0][0] + ((interior_size - w) / 2),
                             rect[0][1] + ((interior_size - h) / 2) - 10),
                            letters[i][j], fill="black", font=font
                        )

        img.save(filename)

    def solve(self):
        """
        Enforce node and arc consistency, and then solve the CSP.
        """
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())

    def enforce_node_consistency(self):
        """
        Mise à jour des domaines pour assurer la cohérence nodale.
        Supprime les mots qui n'ont pas la bonne longueur pour chaque variable.
        """
        for variable in list(self.domains.keys()):
            mots_valides = set()
            for mot in self.domains[variable]:
                if len(mot) == variable.length:
                    mots_valides.add(mot)
            self.domains[variable] = mots_valides

    def revise(self, x, y):
        """
        Rend la variable x arc-cohérente avec y.
        Supprime de self.domains[x] les valeurs sans correspondance compatible dans y.
        Retourne True si modification, False sinon.
        """
        modifie = False
        chevauchement = self.crossword.overlaps.get((x, y))
        if chevauchement is None:
            return False
        indice_x, indice_y = chevauchement
        a_supprimer = set()
        for mot_x in self.domains[x]:
            compatible_trouve = False
            for mot_y in self.domains[y]:
                if mot_x[indice_x] == mot_y[indice_y]:
                    compatible_trouve = True
                    break
            if not compatible_trouve:
                a_supprimer.add(mot_x)
                modifie = True
        for mot in a_supprimer:
            self.domains[x].remove(mot)
        return modifie

    def ac3(self, arcs=None):
        """
        Applique l'algorithme AC-3 pour assurer la cohérence d'arc.
        Utilise une file d'arcs à vérifier.
        Retourne True si cohérence assurée, False si un domaine vide.
        """
        if arcs is None:
            file_attente = deque()
            for variable in self.crossword.variables:
                for voisin in self.crossword.neighbors(variable):
                    file_attente.append((variable, voisin))
        else:
            file_attente = deque(arcs)
        
        while file_attente:
            (x, y) = file_attente.popleft()
            if self.revise(x, y):
                if len(self.domains[x]) == 0:
                    return False
                for z in self.crossword.neighbors(x):
                    if z != y:
                        file_attente.append((z, x))
        return True

    def assignment_complete(self, assignment):
        """
        Retourne True si l'assignation est complète (toutes variables assignées).
        """
        return len(assignment) == len(self.crossword.variables)

    def consistent(self, assignment):
        """
        Vérifie si l'assignation est cohérente : mots uniques, bonnes longueurs, pas de conflits.
        """
        # Vérifier unicité des mots
        mots_assignes = list(assignment.values())
        if len(mots_assignes) != len(set(mots_assignes)):
            return False
        
        # Vérifier longueurs
        for variable, mot in assignment.items():
            if len(mot) != variable.length:
                return False
        
        # Vérifier conflits aux chevauchements
        for var1 in assignment:
            for var2 in assignment:
                if var1 != var2:
                    chevauchement = self.crossword.overlaps.get((var1, var2))
                    if chevauchement:
                        i, j = chevauchement
                        if assignment[var1][i] != assignment[var2][j]:
                            return False
        return True

    def order_domain_values(self, var, assignment):
        """
        Retourne les valeurs du domaine de var ordonnées par heuristique LCV.
        Valeurs qui éliminent le moins de choix pour les voisins en premier.
        """
        voisins_non_assignes = [v for v in self.crossword.neighbors(var) if v not in assignment]
        
        def nombre_elimines(valeur):
            elimines = 0
            for voisin in voisins_non_assignes:
                chevauchement = self.crossword.overlaps[(var, voisin)]
                i, j = chevauchement
                for mot_voisin in self.domains[voisin]:
                    if valeur[i] != mot_voisin[j]:
                        elimines += 1
            return elimines
        
        valeurs = list(self.domains[var])
        valeurs.sort(key=nombre_elimines)
        return valeurs

    def select_unassigned_variable(self, assignment):
        """
        Sélectionne une variable non assignée avec MRV, puis degré pour départager.
        """
        non_assignes = [v for v in self.crossword.variables if v not in assignment]
        non_assignes.sort(key=lambda v: (len(self.domains[v]), -len(self.crossword.neighbors(v))))
        return non_assignes[0]

    def backtrack(self, assignment):
        """
        Recherche par backtracking pour trouver une assignation complète.
        Utilise des heuristiques et inférence AC-3.
        Retourne l'assignation si trouvée, None sinon.
        """
        if self.assignment_complete(assignment):
            return assignment
        
        var = self.select_unassigned_variable(assignment)
        for valeur in self.order_domain_values(var, assignment):
            assignment[var] = valeur
            if self.consistent(assignment):
                # Sauvegarde des domaines actuels
                domaines_sauvegardes = copy.deepcopy(self.domains)
                
                # Inférence : AC-3 sur arcs pertinents
                arcs_inference = [(z, var) for z in self.crossword.neighbors(var) if z not in assignment]
                if self.ac3(arcs_inference):
                    resultat = self.backtrack(assignment)
                    if resultat is not None:
                        return resultat
                
                # Restauration des domaines
                self.domains = domaines_sauvegardes
            
            del assignment[var]
        return None


def main():

    # Check usage
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")

    # Parse command-line arguments
    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None

    # Generate crossword
    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()

    # Print result
    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()