// Nguyen Nguyen, Spencer Steadman, Tanishqa Gautam, Tyler Duszak
// MATH 4175, Project 3. Position 1 is the most significant bit.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using Table = std::array<std::array<int, 8>, 8>;
using Pairs = std::vector<std::pair<int,int>>;
constexpr std::array<int,8> box{6,5,1,0,3,2,7,4};
constexpr int start = 0b110110, finish = 0b100000;

int parity(int word) { return std::bitset<6>(word).count() % 2; }

int word(const std::string& s) {
    if (s.size() != 6 || s.find_first_not_of("01") != s.npos)
        throw std::runtime_error("expected a six-bit binary word");
    return std::stoi(s, nullptr, 2);
}

Pairs load(const char* path) {
    std::ifstream input(path);
    if (!input) throw std::runtime_error("cannot open pair file");
    std::string line;
    Pairs pairs;
    while (std::getline(input, line)) {
        std::istringstream row(line);
        std::string p, c, extra;
        if (!(row >> p >> c) || row >> extra)
            throw std::runtime_error("expected plaintext ciphertext");
        pairs.emplace_back(word(p), word(c));
    }
    if (input.bad() || pairs.size() != 6)
        throw std::runtime_error("expected six pairs");
    return pairs;
}

// Count equal input/output parities, then subtract half the inputs.
Table linear_table() {
    Table t{};
    for (int a = 0; a < 8; ++a)
        for (int b = 0; b < 8; ++b) {
            int equal = 0;
            for (int x = 0; x < 8; ++x)
                equal += parity(a & x) == parity(b & box[x]);
            t[a][b] = equal - 4;
        }
    return t;
}

// Route each selected source wire to its destination in Figure 1.
int permute(int mask) {
    constexpr int destination[]{1,4,5,2,3,6};
    int routed = 0;
    for (int i = 0; i < 6; ++i)
        if (mask & (32 >> i)) routed |= 1 << (6-destination[i]);
    return routed;
}

int layer(const Table& t, int in, int out) {
    return t[in >> 3][out >> 3] * t[in & 7][out & 7];
}

void trail(const Table& t) {
    // The permutation is self-inverse. H fixes F, so only B is free.
    int f = permute(finish), best = 0, chosen = 0;
    for (int b = 0; b < 64; ++b) {
        int score = layer(t,start,b) * layer(t,permute(b),f);
        if (std::abs(score) > std::abs(best)) {
            best = score;
            chosen = b;
        }
    }
    // Correlation per box is table entry / 4, including 1 for (0,0).
    // The four-box product divided by two is the signed trail bias.
    std::cout << "B " << std::bitset<6>(chosen)
              << " E " << std::bitset<6>(permute(chosen))
              << " F " << std::bitset<6>(f)
              << "\nBias before key mixing: " << best << "/512\n";
}

void counters(const Pairs& pairs) {
    std::array<int,8> inverse{}, counts{};
    for (int x = 0; x < 8; ++x) inverse[box[x]] = x;
    std::cout << "key  pair parities  zeros\n";
    for (int k = 0; k < 8; ++k) {
        std::cout << std::bitset<3>(k) << "  ";
        for (auto [p,c] : pairs) {
            // Undo K4 on the left block. H1 is its inverse's top bit.
            int h1 = inverse[(c >> 3) ^ k] >> 2;
            int value = parity(p & start) ^ h1;
            std::cout << value << ' ';
            counts[k] += value == 0;
        }
        std::cout << "  " << counts[k] << '\n';
    }
    // Either sign is possible because the key parity is unknown.
    int peak = 0;
    for (int n : counts) peak = std::max(peak, std::abs(n-3));
    std::cout << "Candidates:";
    for (int k = 0; k < 8; ++k)
        if (std::abs(counts[k]-3) == peak)
            std::cout << ' ' << std::bitset<3>(k);
    std::cout << '\n';
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("usage: project3_linear PAIRS");
        auto pairs = load(argv[1]);
        auto t = linear_table();
        std::cout << "a/b   0  1  2  3  4  5  6  7\n";
        for (int a = 0; a < 8; ++a) {
            std::cout << a << "   ";
            for (int n : t[a]) std::cout << std::setw(3) << n;
            std::cout << '\n';
        }
        trail(t);
        counters(pairs);
    } catch (const std::exception& err) {
        std::cerr << err.what() << '\n';
        return 1;
    }
}
