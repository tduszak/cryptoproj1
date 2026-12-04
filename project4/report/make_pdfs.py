"""Render the Project 4 submission PDFs from the C++ source and saved stdout."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

PROJECT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = letter
MARGIN = 54
BODY_WIDTH = WIDTH - 2 * MARGIN
INK = colors.HexColor("#1C2430")
ACCENT = colors.HexColor("#15475B")
MUTED = colors.HexColor("#485564")
RULE = colors.HexColor("#CCD5DB")
TINT = colors.HexColor("#EAF2F4")
PALE = colors.HexColor("#F4F6F7")
BODY = ParagraphStyle(
    "Body", fontName="Times-Roman", fontSize=11, leading=14,
    textColor=INK,
)
DESTINATION = (0, 3, 4, 1, 2, 5)


def read_results():
    """Read the four numerical tables and conclusion from the program report."""
    _, ddt, trails, tuples, scores, conclusion = (
        (PROJECT / "results/report.txt").read_text().strip().split("\n\n")
    )
    tables = [
        [line.split() for line in block.splitlines()[2:]]
        for block in (ddt, trails, tuples, scores)
    ]
    shapes = [(8, 9), (3, 11), (6, 7), (8, 5)]
    for rows, (height, width) in zip(tables, shapes):
        if len(rows) != height or any(len(row) != width for row in rows):
            raise ValueError("The saved program report has an unexpected table format.")
    label, suffix = conclusion.split(": ", 1)
    if label != "Recovered suffix" or len(suffix) != 3:
        raise ValueError("The assignment report must contain a unique winning suffix.")
    return (*tables, suffix)


def pdf_file(filename, title, roster):
    pdf = Canvas(str(PROJECT / "submission" / filename), pagesize=letter, invariant=1)
    pdf.setTitle(title)
    pdf.setAuthor(roster)
    pdf.setSubject("Virginia Tech MATH 4175, Project 4")
    return pdf


def page_header(pdf, roster, title):
    pdf.setFillColor(INK)
    pdf.setFont("Times-Roman", 11)
    pdf.drawString(MARGIN, HEIGHT - 53, roster)
    pdf.setStrokeColor(ACCENT)
    pdf.setLineWidth(0.7)
    pdf.line(MARGIN, HEIGHT - 70, WIDTH - MARGIN, HEIGHT - 70)
    pdf.setFont("Helvetica", 9)
    pdf.setFillColor(ACCENT)
    pdf.drawString(MARGIN, HEIGHT - 89, "MATH 4175   /   PROJECT 4")
    pdf.setFillColor(INK)
    pdf.setFont("Times-Bold", 24)
    pdf.drawString(MARGIN, HEIGHT - 119, title)
    return HEIGHT - 147


def page_footer(pdf, page):
    pdf.setFillColor(MUTED)
    pdf.setFont("Times-Roman", 10)
    pdf.drawCentredString(WIDTH / 2, 34, str(page))
    pdf.showPage()


def heading(pdf, y, text):
    pdf.setFillColor(ACCENT)
    pdf.setFont("Times-Bold", 13)
    pdf.drawString(MARGIN, y, text)
    return y - 9


def paragraph(pdf, y, text):
    block = Paragraph(text, BODY)
    _, height = block.wrap(BODY_WIDTH, y)
    block.drawOn(pdf, MARGIN, y - height)
    return y - height - 9


def table(pdf, y, headers, rows, widths, selected=()):
    content = Table([headers, *rows], colWidths=widths, rowHeights=18)
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), TINT),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Courier"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.65, RULE),
        ("LINEBELOW", (0, -1), (-1, -1), 0.65, RULE),
    ]
    for row in selected:
        commands.extend([
            ("BACKGROUND", (0, row), (-1, row), TINT),
            ("FONTNAME", (0, row), (-1, row), "Courier-Bold"),
        ])
    content.setStyle(TableStyle(commands))
    width, height = content.wrap(BODY_WIDTH, y)
    content.drawOn(pdf, (WIDTH - width) / 2, y - height)
    return y - height - 12


def output_pdf(roster, ddt, trails, tuples, scores, suffix):
    title = "Differential cryptanalysis of a six-bit SPN"
    pdf = pdf_file("project4_output.pdf", title, roster)
    y = page_header(pdf, roster, title)

    y = heading(pdf, y, "1. Difference distribution table")
    y = paragraph(pdf, y, "Entry <i>D</i>[<i>a</i>, <i>b</i>] counts the three-bit inputs "
                  "<i>u</i> for which <i>S</i>(<i>u</i>) XOR <i>S</i>(<i>u</i> XOR <i>a</i>) "
                  "equals <i>b</i>. Rows are input differences and columns are output "
                  "differences, both in decimal. Each row sums to 8.")
    y = table(pdf, y, ["a / b", *map(str, range(8))], ddt, [48] * 9)
    y = paragraph(pdf, y, "For example, input difference 001 gives output differences "
                  "001 and 011 four times each. All other counts in that row are zero.")

    y = heading(pdf, y - 3, "2. Trails from P6 to H")
    y = paragraph(pdf, y, "Key mixing preserves each XOR difference. The wire permutation "
                  "routes <i>B</i> to <i>E</i> and <i>F</i> to <i>H</i>. The three diagrams "
                  "trace the paths to H6, H5-H6, and H4-H6 at the input of S<sub>32</sub>.")
    y = table(pdf, y, ["Trail", "P", "B", "E", "F", "H"],
              [row[:6] for row in trails], [72] * 6)

    y = heading(pdf, y - 3, "3. Total propagation ratios")
    y = paragraph(pdf, y, "Divide each S-box count by 8 and multiply the four ratios along "
                  "the trail. An unchanged box contributes 8/8.")
    ratios = [[row[0], *(f"{count}/8" for count in row[6:10]), row[-1]] for row in trails]
    y = table(pdf, y, ["Trail", "S11", "S12", "S21", "S22", "Product R"],
              ratios, [72] * 6)
    if y < 50:
        raise ValueError("First results page exceeds its content area.")
    page_footer(pdf, 1)

    y = page_header(pdf, roster, "Tuple filtering and subkey recovery")
    y = heading(pdf, y, "4. Filter the six tuples")
    y = paragraph(pdf, y, "Each trail has zero difference on the left half of <i>H</i>. "
                  "S<sub>31</sub> and the final XOR preserve equality on that half, so keep "
                  "a tuple exactly when the first three bits of <i>y</i> XOR <i>y</i>* are 000.")
    kept = [index for index, row in enumerate(tuples, 1) if row[-1] == "yes"]
    y = table(pdf, y, ["Row", "x", "x*", "y", "y*", "y XOR y*", "Keep"],
              tuples, [43, 64, 64, 64, 64, 90, 51], selected=kept)
    rows_text = ", ".join(str(index) for index in kept[:-1]) + f", and {kept[-1]}"
    y = paragraph(pdf, y, f"Rows {rows_text} pass the filter. The table lists each tuple "
                  "in the order (<i>x</i>, <i>x</i>*, <i>y</i>, <i>y</i>*).")

    y = heading(pdf, y - 4, "5. Counters and weighted scores for K4")
    y = paragraph(pdf, y, "For a guess <i>k</i>, XOR <i>k</i> into each right ciphertext "
                  "block, apply the inverse of S<sub>32</sub>, and XOR the recovered inputs. "
                  "Increment <i>c</i><sub>1</sub>, <i>c</i><sub>2</sub>, or <i>c</i><sub>3</sub> "
                  "for differences 001, 011, or 111, respectively.")
    y = paragraph(pdf, y, "The weighted count is <i>C</i> = "
                  "<i>R</i><sub>1</sub><i>c</i><sub>1</sub> + "
                  "<i>R</i><sub>2</sub><i>c</i><sub>2</sub> + "
                  "<i>R</i><sub>3</sub><i>c</i><sub>3</sub>.")
    winners = [index for index, row in enumerate(scores, 1) if row[0] == suffix]
    y = table(pdf, y, ["K4 suffix", "c1 (Tr1)", "c2 (Tr2)", "c3 (Tr3)", "C"],
              scores, [84] * 5, selected=winners)
    score = scores[winners[0] - 1][-1]
    y = paragraph(pdf, y, f"The unique highest score is <b>{score}</b>. "
                  f"The last three bits of <i>K</i><sub>4</sub> are <b>{suffix}</b>.")
    if y < 50:
        raise ValueError("Second results page exceeds its content area.")
    page_footer(pdf, 2)
    pdf.save()


def source_pdf(roster, lines):
    title = "Commented C++17 source"
    pdf = pdf_file("project4_code.pdf", title, roster)
    per_page = 59
    for first in range(0, len(lines), per_page):
        y = page_header(pdf, roster, title)
        pdf.setFont("Courier", 8.4)
        for number, line in enumerate(lines[first:first + per_page], first + 1):
            if stringWidth(line, "Courier", 8.4) > BODY_WIDTH - 29:
                raise ValueError(f"Source line {number} is too wide for its PDF column.")
            pdf.setFillColor(MUTED)
            pdf.drawRightString(MARGIN + 16, y, str(number))
            pdf.setFillColor(ACCENT if line.lstrip().startswith("//") else INK)
            pdf.drawString(MARGIN + 29, y, line)
            y -= 9.8
        if first + per_page >= len(lines):
            data = (PROJECT / "data/known_quadruples.txt").read_text().splitlines()
            if y < 130:
                page_footer(pdf, first // per_page + 1)
                y = page_header(pdf, roster, "Assignment input")
                first += per_page
            y = heading(pdf, y - 6, "Assignment input (x y x* y*)")
            pdf.setFillColor(INK)
            pdf.setFont("Courier", 8.4)
            for line in data:
                pdf.drawString(MARGIN + 29, y - 2, line)
                y -= 9.8
        page_footer(pdf, first // per_page + 1)
    pdf.save()


def trail_pdf(roster, row, number):
    name, p, b, e, f, h, *factors, ratio = row
    wires_text = ("H6", "H5-H6", "H4-H6")[number - 1]
    title = f"Trail {number} from P6 to {wires_text}"
    pdf = pdf_file(f"project4_trail{number}.pdf", title, roster)
    y = page_header(pdf, roster, title)
    paragraph(pdf, y + 2, f"Propagation ratio R{number} = <b>{ratio}</b>. Dark wires "
              "carry a difference of 1. The trail ends at the input to S<sub>32</sub>.")

    columns = (124, 182, 240, 372, 430, 488)
    straight = tuple(range(len(columns)))
    segments = []

    def connect(difference, start_y, end_y, route=straight):
        for source, target in enumerate(route):
            segments.append((difference[source] == "1", columns[source], start_y,
                             columns[target], end_y))

    for start, end in ((b, e), (f, h)):
        if "".join(start[source] for source in DESTINATION) != end:
            raise ValueError(f"{name} is inconsistent with the wire permutation.")

    for key, y in enumerate((590, 400, 210), 1):
        pdf.setFillColor(PALE)
        pdf.setStrokeColor(RULE)
        pdf.rect(104, y - 7, 404, 14, stroke=1, fill=1)
        pdf.setFillColor(MUTED)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(516, y - 3, f"XOR K{key}")

    connect(p, 615, 547)
    connect(b, 510, 482)
    connect(b, 482, 424, DESTINATION)
    connect(e, 424, 362)
    connect(f, 325, 297)
    connect(f, 297, 239, DESTINATION)
    connect(h, 239, 165)
    for active, x1, y1, x2, y2 in sorted(segments, key=lambda segment: segment[0]):
        pdf.setStrokeColor(ACCENT if active else RULE)
        pdf.setLineWidth(2.4 if active else 0.7)
        pdf.line(x1, y1, x2, y2)

    for stage, top, delta in ((1, 547, p), (2, 362, e), (3, 165, h)):
        for half, (first, last) in enumerate(((0, 2), (3, 5)), 1):
            active = "1" in delta[first:last + 1]
            left = columns[first] - 15
            width = columns[last] - columns[first] + 30
            pdf.setFillColor(TINT if active else PALE)
            pdf.setStrokeColor(ACCENT if active else RULE)
            pdf.setLineWidth(1.1 if active else 0.65)
            pdf.rect(left, top - 37, width, 37, stroke=1, fill=1)
            pdf.setFillColor(INK)
            pdf.setFont("Helvetica-Bold", 11)
            pdf.drawCentredString(left + width / 2, top - 23, f"S{stage}{half}")

    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica", 9)
    for index, x in enumerate(columns, 1):
        pdf.drawCentredString(x, 623, str(index))
    markers = (("P", 615, p), ("A", 564, None), ("B", 482, b), ("D", 424, None),
               ("E", 375, e), ("F", 297, f), ("G", 239, None), ("H", 181, h))
    for stage, y, difference in markers:
        pdf.setFillColor(MUTED)
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawRightString(93, y - 3, stage)
        if difference:
            pdf.setFillColor(ACCENT)
            pdf.setFont("Courier", 9)
            pdf.drawString(515, y - 3, difference)

    table(pdf, 102, ["Trail", "S11", "S12", "S21", "S22", "Product R"],
          [[name, *(f"{count}/8" for count in factors), ratio]], [72] * 6)
    page_footer(pdf, 1)
    pdf.save()


def main():
    source = (PROJECT / "src/main.cpp").read_text().splitlines()
    roster = ", ".join(source[0].removeprefix("// ").split("  "))
    ddt, trails, tuples, scores, suffix = read_results()
    source_pdf(roster, source)
    output_pdf(roster, ddt, trails, tuples, scores, suffix)
    for index, trail in enumerate(trails, 1):
        trail_pdf(roster, trail, index)


if __name__ == "__main__":
    main()
