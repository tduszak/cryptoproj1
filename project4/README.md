# Project 4 — Differential cryptanalysis of a six-bit SPN

Virginia Tech MATH 4175. Project 4 uses the S-box, wire permutation, and bit numbering from [Project 3](../project3/README.md). See its [C++ source](../project3/src/main.cpp) for the S-box and permutation and its [diagram source](../project3/report/project3_trail.tex) for the wire labels. Bits 1–6 run from left to right, and `H` is the input to the third S-box layer.

## Assignment

1. Build an 8 × 8 difference distribution table for the 3-bit S-box. A cell counts inputs that produce the column's output XOR difference for the row's input XOR difference. Section 4.4, slide 7, is the referenced table example.
2. Find three trails from input difference `000001` (P6) to `000001`, `000011`, and `000111` at `H`. These endpoints activate H6, H5–H6, and H4–H6 of the right-hand half, respectively. Draw one PDF per trail.
3. Compute each trail's total propagation ratio, `R1`, `R2`, and `R3`, from its S-box transitions.
4. Filter the six supplied rows and report the three suitable 4-tuples.
5. For each candidate `K4` suffix from `000` through `111`, report the three trail counters and the weighted score `C = R1*c1 + R2*c2 + R3*c3`. Use the scores to state the recovered suffix.

## Repository layout

| Path | Contents |
| --- | --- |
| `data/known_quadruples.txt` | Six rows from question 4 in the printed column order `x y x* y*`. Each word is six bits. |
| `src/` | Planned C++17 implementation. The root CMake build can add a `project4_differential` target when the source is ready. |
| `results/` | Planned text output with the DDT, trails and ratios, filtered rows, candidate scores, and conclusion. |
| `report/` | Planned LaTeX sources for the code listing, typed results, and three trail diagrams. |
| `submission/` | Final commented source, typed output, PDF copies as required by the assignment, and three individual trail PDFs. |

The handout writes tuples as `(x, x*, y, y*)` and prints the table as `x y x* y*`. The data file follows the table. Map columns by name when reading it. The `(x, y)` columns correspond to [Project 3's input](../project3/data/known_pairs.txt).

Confirm the Project 4 participants before preparing the final files. The handout requires their names at the top of the files and separate, unzipped submissions.
