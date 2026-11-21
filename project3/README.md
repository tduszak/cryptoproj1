# Project 3 — Linear cryptanalysis of a six-bit SPN

[Answers to all six questions](submission/project3_output.pdf) · [Trail diagram](submission/project3_trail.pdf) · [Commented source listing](submission/project3_code.pdf)

Participants: Nguyen Nguyen, Spencer Steadman, Tanishqa Gautam, Tyler Duszak. The three PDFs are the separate course upload files.

The trail uses mask pair (6,4) in S11, S12, and S21. Each approximation always complements the selected parity. The combined bias before key mixing is −½. The six known pairs give constant parity only for K4 prefixes 000 and 010. This determines the first and third bits as zero. Toggling the second bit complements every parity, which either sign of the unknown key parity can explain.

## Build and run

From the repository root, using C++17 and CMake:

```sh
cmake -S . -B build
cmake --build build --target project3_linear
./build/project3_linear project3/data/known_pairs.txt
```

[main.cpp](src/main.cpp) computes the centered table, searches all 64 intermediate masks in ascending order, and prints the eight candidate counters. The [input](data/known_pairs.txt) contains six rows of fixed-width binary pairs from the assignment. Compare stdout with the [saved report](results/report.txt).

## Reproduce the PDFs

After building, run from the repository root with pdfLaTeX, TikZ, fancyvrb, and Latin Modern installed:

```sh
cd project3
mkdir -p ../build/project3
../build/project3_linear data/known_pairs.txt > results/report.txt
sed -n '1,9p' results/report.txt > results/lat.txt
sed -n '12,20p' results/report.txt > results/counters.txt
for part in code output trail; do
  pdflatex -halt-on-error -output-directory=../build/project3 "report/project3_$part.tex" &&
    cp "../build/project3/project3_$part.pdf" submission/ || exit 1
done
```

The code PDF includes the compiled source and the input data. The output PDF includes the program's numeric tables and the derivations. The diagram follows Figure 1 of the assignment, with active wires highlighted through H1. Section 4.3 slides 18 and 22 provided the table and diagram conventions.

## Verification

A separate bit-vector calculation checked all 64 table entries. Forward substitution checked the 48 key/pair evaluations independently of the program's inverse lookup. Direct evaluation of both SPN rounds on all 64 plaintexts confirmed the constant unkeyed parity. The PDF tables matched those calculations and all six rendered pages were inspected.
