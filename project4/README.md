# Project 4 — Differential cryptanalysis of a six-bit SPN

Nguyen Nguyen, Spencer Steadman, Tanishqa Gautam, Tyler Duszak

Virginia Tech MATH 4175. Project 4 uses the [Project 3 S-box and wire permutation](../project3/src/main.cpp). Positions 1–6 run from left to right, and the trail endpoint H is the input to the third S-box layer.

## Results

| Trail | Input P | After round 1 B | Before round 2 E | After round 2 F | Endpoint H | Propagation ratio |
| --- | --- | --- | --- | --- | --- | --- |
| Tr1 | `000001` | `000001` | `000001` | `000001` | `000001` | 1/4 |
| Tr2 | `000001` | `000011` | `001001` | `001001` | `000011` | 1/8 |
| Tr3 | `000001` | `000011` | `001001` | `011001` | `000111` | 1/8 |

Rows 2, 4, and 6 pass the ciphertext-difference filter. The unique highest weighted score is **1/2** for **`011`**, the last three bits of K4. Each trail contributes one match for that guess. The [program output](results/report.txt) contains the full difference distribution table, all six filtering decisions, and all eight sets of counters and scores.

## Build and reproduce

From the repository root, with a C++17 compiler and CMake 3.10 or newer:

```sh
cmake -S . -B build
cmake --build build --target project4_differential
./build/project4_differential project4/data/known_quadruples.txt
```

The data file uses the handout's printed column order `x y x* y*`. The report lists tuples in the assignment's notation `(x, x*, y, y*)`. The program accepts six rows of four six-bit words and checks that every plaintext pair has XOR difference `000001`.

Regenerate the saved results and PDFs with Python 3.9 or newer and ReportLab:

```sh
./build/project4_differential project4/data/known_quadruples.txt > project4/results/report.txt
python3 project4/report/make_pdfs.py
```

The PDF generator uses the saved numeric tables for the results and diagrams and includes the complete [C++ source](src/main.cpp) and [input file](data/known_quadruples.txt) in the code listing.

## Verification

- Independent enumeration of unordered S-box input pairs reproduced all 64 DDT entries.
- Enumeration of all 64 first-round inputs and 64 second-round subkeys found one nonzero trail to each requested endpoint and reproduced its propagation ratio.
- Independent forward S-box evaluation reproduced the three filtered rows, all 24 counters, and all eight weighted scores. Checking all complete key assignments against the 12 given plaintext/ciphertext combinations also confirmed the winning suffix.
- The saved text report matches a clean build. All PDF pages were rendered and checked against the program output and source.

## Submission files

Use separate files as specified by the handout.

- [Commented C++ source](src/main.cpp) and [source listing PDF](submission/project4_code.pdf)
- [Typed results PDF](submission/project4_output.pdf)
- Trail diagrams for [Tr1](submission/project4_trail1.pdf), [Tr2](submission/project4_trail2.pdf), and [Tr3](submission/project4_trail3.pdf)
