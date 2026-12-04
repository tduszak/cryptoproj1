// Nguyen Nguyen, Spencer Steadman, Tanishqa Gautam, Tyler Duszak
// MATH 4175, Project 4. Position 1 is the most significant bit.
#include <algorithm>
#include <array>
#include <bitset>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

using Box = std::array<int, 8>;
using DifferenceTable = std::array<Box, 8>;

// The substitution and wire destinations are those of Project 3.
constexpr Box sbox{6, 5, 1, 0, 3, 2, 7, 4};
constexpr std::array<int, 6> destination{1, 4, 5, 2, 3, 6};
constexpr int input_difference = 0b000001;
constexpr std::array<int, 3> endpoints{0b000001, 0b000011, 0b000111};
constexpr int ratio_denominator = 8 * 8 * 8 * 8;
constexpr std::size_t tuple_count = 6;

struct Quadruple {
    int x, y, x_star, y_star;

    int ciphertext_difference() const { return y ^ y_star; }

    // All three trails leave the left input to S31 unchanged.
    bool passes_filter() const { return (ciphertext_difference() >> 3) == 0; }
};

struct Trail {
    int b, e, f, h;
    std::array<int, 4> counts;  // S11, S12, S21, S22

    int numerator() const {
        return std::accumulate(counts.begin(), counts.end(), 1, std::multiplies<int>{});
    }
};

using Trails = std::array<Trail, endpoints.size()>;

struct Score {
    std::array<int, endpoints.size()> counters{};
    int numerator = 0;
};

using Scores = std::array<Score, 8>;

int word(const std::string& bits) {
    if (bits.size() != 6 || bits.find_first_not_of("01") != std::string::npos)
        throw std::runtime_error("expected a six-bit binary word");
    return std::stoi(bits, nullptr, 2);
}

std::vector<Quadruple> load(const char* path) {
    std::ifstream input(path);
    if (!input)
        throw std::runtime_error(std::string("cannot open tuple file: ") + path);

    std::vector<Quadruple> rows;
    std::string line;
    while (std::getline(input, line)) {
        std::istringstream fields(line);
        std::string x, y, x_star, y_star, extra;
        if (!(fields >> x >> y >> x_star >> y_star) || fields >> extra)
            throw std::runtime_error("expected four words per row: x y x* y*");

        Quadruple row{word(x), word(y), word(x_star), word(y_star)};
        if ((row.x ^ row.x_star) != input_difference)
            throw std::runtime_error("expected x XOR x* = 000001 in every row");
        if (row.y == row.y_star)
            throw std::runtime_error("distinct plaintexts must have distinct ciphertexts");
        rows.push_back(row);
    }
    if (!input.eof() || input.bad())
        throw std::runtime_error("could not read the complete tuple file");
    if (rows.size() != tuple_count)
        throw std::runtime_error("expected six rows");
    return rows;
}

DifferenceTable difference_table() {
    DifferenceTable table{};
    for (int a = 0; a < 8; ++a)
        for (int x = 0; x < 8; ++x)
            ++table[a][sbox[x] ^ sbox[x ^ a]];
    return table;
}

int permute(int bits) {
    int routed = 0;
    for (int wire = 0; wire < 6; ++wire)
        if (bits & (32 >> wire))
            routed |= 1 << (6 - destination[wire]);
    return routed;
}

Trail find_trail(const DifferenceTable& table, int h) {
    // K1, K2, and K3 XORs cancel in differences. The self-inverse
    // permutation fixes F from H, so only the first output B is free.
    const int f = permute(h);
    Trail best{};
    for (int b = 0; b < 64; ++b) {
        const int e = permute(b);
        Trail candidate{b, e, f, h, {
            table[input_difference >> 3][b >> 3], table[input_difference & 7][b & 7],
            table[e >> 3][f >> 3], table[e & 7][f & 7]
        }};
        // Four equally sized S-box domains give all candidates the same denominator.
        if (candidate.numerator() > best.numerator())
            best = candidate;
    }
    if (best.numerator() == 0)
        throw std::runtime_error("no nonzero trail reaches the requested endpoint");
    return best;
}

Scores score_suffixes(const std::vector<Quadruple>& rows, const Trails& trails) {
    Box inverse{};
    for (int x = 0; x < 8; ++x)
        inverse[sbox[x]] = x;

    Scores scores{};
    for (const auto& row : rows) {
        if (!row.passes_filter())
            continue;

        for (int key = 0; key < 8; ++key) {
            // The guess undoes K4 on both right blocks before undoing S32.
            const int h = inverse[(row.y & 7) ^ key];
            const int h_star = inverse[(row.y_star & 7) ^ key];
            for (std::size_t i = 0; i < trails.size(); ++i)
                if ((h ^ h_star) == trails[i].h)
                    ++scores[key].counters[i];
        }
    }
    for (auto& score : scores)
        for (std::size_t i = 0; i < trails.size(); ++i)
            score.numerator += score.counters[i] * trails[i].numerator();
    return scores;
}

std::string fraction(int numerator) {
    const int divisor = std::gcd(numerator, ratio_denominator);
    const int denominator = ratio_denominator / divisor;
    const std::string whole = std::to_string(numerator / divisor);
    return denominator == 1 ? whole : whole + "/" + std::to_string(denominator);
}

void print_report(const DifferenceTable& table, const Trails& trails,
                  const std::vector<Quadruple>& rows, const Scores& scores) {
    std::cout << "MATH 4175 - Project 4\nDifferential cryptanalysis of a six-bit SPN\n"
              << "\n1. Difference distribution table\na/b   0  1  2  3  4  5  6  7\n";
    for (int a = 0; a < 8; ++a) {
        std::cout << a << "   ";
        for (int count : table[a])
            std::cout << std::setw(3) << count;
        std::cout << '\n';
    }

    std::cout << "\n2-3. Trails and propagation ratios\n"
              << "Trail  P       B       E       F       H       S11 S12 S21 S22  R\n";
    for (std::size_t i = 0; i < trails.size(); ++i) {
        const auto& trail = trails[i];
        std::cout << "Tr" << i + 1 << "    " << std::bitset<6>(input_difference) << "  "
                  << std::bitset<6>(trail.b) << "  " << std::bitset<6>(trail.e) << "  "
                  << std::bitset<6>(trail.f) << "  " << std::bitset<6>(trail.h) << "   ";
        for (int count : trail.counts)
            std::cout << std::setw(3) << count << ' ';
        std::cout << ' ' << fraction(trail.numerator()) << '\n';
    }

    std::cout << "\n4. Tuple filtering\nRow  x       x*      y       y*      y^y*    Keep\n";
    for (std::size_t i = 0; i < rows.size(); ++i) {
        const auto& row = rows[i];
        std::cout << i + 1 << "    " << std::bitset<6>(row.x) << "  "
                  << std::bitset<6>(row.x_star) << "  " << std::bitset<6>(row.y) << "  "
                  << std::bitset<6>(row.y_star) << "  "
                  << std::bitset<6>(row.ciphertext_difference()) << "  "
                  << (row.passes_filter() ? "yes" : "no") << '\n';
    }

    std::cout << "\n5. Candidate counters and weighted scores\nKey   c1  c2  c3   C\n";
    int best = 0;
    for (std::size_t key = 0; key < scores.size(); ++key) {
        const auto& score = scores[key];
        std::cout << std::bitset<3>(key);
        for (int count : score.counters)
            std::cout << std::setw(4) << count;
        std::cout << "   " << fraction(score.numerator) << '\n';
        best = std::max(best, score.numerator);
    }

    std::vector<std::bitset<3>> winners;
    for (std::size_t key = 0; key < scores.size(); ++key)
        if (scores[key].numerator == best)
            winners.emplace_back(key);

    std::cout << (winners.size() == 1 ? "\nRecovered suffix:" : "\nTied suffixes:");
    for (const auto& key : winners)
        std::cout << ' ' << key;
    std::cout << '\n';
}

} // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 2)
            throw std::runtime_error("usage: project4_differential TUPLES");
        const auto rows = load(argv[1]);
        const auto table = difference_table();
        Trails trails{};
        for (std::size_t i = 0; i < endpoints.size(); ++i)
            trails[i] = find_trail(table, endpoints[i]);
        print_report(table, trails, rows, score_suffixes(rows, trails));
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
