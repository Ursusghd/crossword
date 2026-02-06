# Crossword Puzzle Generator

A Python-based crossword puzzle generator that uses **Constraint Satisfaction Problem (CSP)** techniques with backtracking search to automatically create valid crossword puzzles from a given structure and word list.

## 📋 Overview

This project implements an intelligent crossword puzzle solver that:
- Takes a crossword structure template and a vocabulary list as input
- Uses CSP algorithms (node consistency, arc consistency AC-3, and backtracking) to find valid word placements
- Generates a complete crossword puzzle with no conflicts
- Outputs the solution both to the terminal and as a PNG image

## 🎯 Features

- **CSP-based Solver**: Implements constraint satisfaction problem techniques
- **Arc Consistency (AC-3)**: Ensures arc consistency to reduce the search space
- **Backtracking Search**: Uses intelligent backtracking with heuristics
- **Minimum Remaining Values (MRV)**: Selects variables with the smallest domain first
- **Least Constraining Value (LCV)**: Orders domain values to minimize conflicts
- **Visual Output**: Generates a PNG image of the completed crossword puzzle

## 📁 Project Structure

```
crossword/
├── crossword/
│   ├── crossword.py          # Core crossword classes (Variable, Crossword)
│   ├── generate.py            # Main solver with CSP algorithms
│   ├── output.png             # Example generated crossword image
│   ├── data/                  # Sample crossword structures and word lists
│   │   ├── structure0.txt
│   │   ├── structure1.txt
│   │   ├── structure2.txt
│   │   ├── words0.txt
│   │   ├── words1.txt
│   │   └── words2.txt
│   └── assets/
│       └── fonts/             # Fonts for image generation
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.x
- PIL/Pillow library for image generation

### Installation

1. Install required dependencies:
```bash
pip install Pillow
```

### Usage

Run the crossword generator with the following command:

```bash
python crossword/generate.py [structure_file] [words_file] [output_file]
```

**Parameters:**
- `structure_file`: Path to the crossword structure template (required)
- `words_file`: Path to the word list file (required)
- `output_file`: Path for the output PNG image (optional)

**Example:**

```bash
python crossword/generate.py crossword/data/structure0.txt crossword/data/words0.txt output.png
```

## 📝 Input File Formats

### Structure File

The structure file defines the crossword grid layout using:
- `_` (underscore) = empty cell that can contain a letter
- `#` (hash) = blocked cell (black square)

**Example** (`structure0.txt`):
```
#___#
#_##_
#_##_
#_##_
#____
```

### Words File

A simple text file with one word per line. Words will be converted to uppercase automatically.

**Example** (`words0.txt`):
```
one
two
three
four
five
six
seven
eight
nine
ten
```

## 🧠 Algorithm Details

### 1. **Node Consistency**
Removes words from each variable's domain that don't match the required length.

### 2. **Arc Consistency (AC-3)**
Ensures that for every pair of overlapping variables, there exists at least one compatible value in each domain. Uses a queue-based approach to propagate constraints.

### 3. **Backtracking Search**
- **Variable Selection**: Uses MRV (Minimum Remaining Values) heuristic, breaking ties with degree heuristic
- **Value Ordering**: Uses LCV (Least Constraining Value) to try values that eliminate the fewest options for neighboring variables
- **Inference**: Applies AC-3 after each assignment to detect failures early

### 4. **Consistency Checking**
Verifies that:
- All assigned words are unique
- Each word matches its variable's length
- Overlapping words have matching letters at intersection points

## 🖼️ Output

The program generates two types of output:

1. **Terminal Output**: ASCII representation of the solved crossword
2. **PNG Image**: High-quality image with white cells and black letters (if output filename is provided)

## 🔧 Technical Implementation

### Key Classes

**`Variable`** ([crossword.py](file:///d:/Download/crossword/crossword/crossword.py#L1-L36))
- Represents a single word slot in the crossword
- Stores position (i, j), direction (ACROSS/DOWN), and length
- Tracks all cells occupied by the variable

**`Crossword`** ([crossword.py](file:///d:/Download/crossword/crossword/crossword.py#L38-L134))
- Parses structure and word files
- Identifies all variables (word slots)
- Computes overlaps between variables
- Provides neighbor relationships

**`CrosswordCreator`** ([generate.py](file:///d:/Download/crossword/crossword/generate.py#L8-L246))
- Implements the CSP solver
- Contains all constraint satisfaction algorithms
- Handles backtracking search with heuristics
- Generates visual output

## 📊 Example

Running the generator with `structure0.txt` and `words0.txt`:

```bash
python crossword/generate.py crossword/data/structure0.txt crossword/data/words0.txt output.png
```

**Terminal Output:**
```
█SIX█
█E██O
█V██N
█E██E
█NINE
```

The program also saves a PNG image with the completed crossword.

## 🎓 Educational Value

This project demonstrates:
- **Constraint Satisfaction Problems (CSP)** in AI
- **Backtracking search** algorithms
- **Heuristic optimization** (MRV, LCV, degree heuristic)
- **Arc consistency** and constraint propagation
- **Graph algorithms** for variable dependencies

## 🤝 Contributing

Feel free to fork this project and submit pull requests for improvements such as:
- Additional heuristics
- Performance optimizations
- Enhanced visualization options
- Support for different crossword formats

## 📄 License

This project is open source and available for educational purposes.

## 🙏 Acknowledgments

This implementation uses classic AI techniques for solving constraint satisfaction problems, commonly taught in artificial intelligence courses.

---

**Note**: The code includes French comments in some sections, reflecting the bilingual nature of the development process.
