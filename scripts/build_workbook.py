import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter
from fmea_data import ROWS, CATEGORIES, RATING_SCALES, PRIORITY_SUMMARY

FONT = "Arial"
wb = openpyxl.Workbook()

HEADER_FILL = PatternFill("solid", fgColor="1F2937")
HEADER_FONT = Font(name=FONT, size=11, bold=True, color="FFFFFF")
SECTION_FILL = PatternFill("solid", fgColor="D9E2F3")
SECTION_FONT = Font(name=FONT, size=11, bold=True)
WRAP = Alignment(wrap_text=True, vertical="top")
THIN = Side(style="thin", color="B7B7B7")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

# ---------------------------------------------------------------- README ---
ws = wb.active
ws.title = "README"
ws.sheet_view.showGridLines = False
readme_lines = [
    ("PROJECT BATHTUB — Phase 0: FMEA for AI Coding Agent Failure Modes", True, 14),
    ("", False, 11),
    ("Purpose", True, 12),
    ("Structured failure-mode taxonomy for LLM coding agents, following classical FMEA method "
     "(severity x occurrence x detectability = RPN).", False, 11),
    ("This table is the conceptual backbone for Phase 1 (instrumentation), Phase 2 (hazard "
     "modeling), and Phase 3 (interface).", False, 11),
    ("", False, 11),
    ("How to read the FMEA sheet", True, 12),
    ("Severity (S), 1-10: consequence if the failure reaches the user/production. 10 = "
     "irreversible loss or security compromise.", False, 11),
    ("Occurrence (O), 1-10: PRIOR ESTIMATE of frequency in typical agent sessions. These are "
     "hypotheses -- Phase 1/2 data exists to calibrate them. Expect revisions.", False, 11),
    ("Detectability (D), 1-10: 1 = the standard toolchain (compiler, tests, linter) almost "
     "always catches it; 10 = nearly impossible to detect with current controls.", False, 11),
    ("RPN = S x O x D (live formula). Sort descending to prioritize. Conditional color scale: "
     "green (low) to red (high).", False, 11),
    ("Phase-1 Signal: the concrete thing to log per run so Phase 2 can model this failure mode "
     "empirically.", False, 11),
    ("", False, 11),
    ("How to use it next week", True, 12),
    ("1. Challenge the O column first -- it encodes the most guesswork. Adjust from your own "
     "agent experience.", False, 11),
    ("2. Sort by RPN. The top ~15 rows define which detection mechanisms to instrument first "
     "in Phase 1.", False, 11),
    ("3. Note the research-critical rows: E1 (error compounding), E9 (verification decay), "
     "H1 (false verification claims), H4 (calibration).", False, 11),
    ("   E1 and E9 are the hazard-curve hypotheses; H1 and H4 are the flagship product checks.",
     False, 11),
    ("4. The Phase-1 Signal column IS the draft logging schema -- each entry maps to a field "
     "or derived metric in the run logs.", False, 11),
    ("", False, 11),
    ("Scope note", True, 12),
    ("Taxonomy covers coding agents specifically (generation + multi-step execution + tool "
     "use). General chatbot failures are out of scope.", False, 11),
    ("Categories: A Spec/Intent, B Knowledge/Hallucination, C Code Correctness, D Environment, "
     "E Agentic Execution, F Context, G Tool Use, H Verification, I Security, J Communication.",
     False, 11),
]
r = 1
for text, bold, size in readme_lines:
    cell = ws.cell(row=r, column=1, value=text)
    cell.font = Font(name=FONT, size=size, bold=bold)
    cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 28 if len(text) > 90 else 16
    r += 1
ws.column_dimensions["A"].width = 130

# --------------------------------------------------------- RATING SCALES ---
ws = wb.create_sheet("Rating Scales")
headers = ["Score", "Severity (S) -- impact if failure reaches user/production",
           "Occurrence (O) -- prior est. frequency in typical sessions",
           "Detectability (D) -- ability of current standard controls to catch it"]
for c, h in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=c, value=h)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = WRAP
    cell.border = BORDER
for i, (score, sev, occ, det) in enumerate(RATING_SCALES, start=2):
    vals = [score, sev, occ, det]
    for c, v in enumerate(vals, start=1):
        cell = ws.cell(row=i, column=c, value=v)
        cell.font = Font(name=FONT, size=10)
        cell.alignment = WRAP
        cell.border = BORDER
ws.freeze_panes = "A2"
widths = [8, 46, 40, 40]
for c, w in enumerate(widths, start=1):
    ws.column_dimensions[get_column_letter(c)].width = w
for i in range(2, 2 + len(RATING_SCALES)):
    ws.row_dimensions[i].height = 42

# Color scale on Score column (10=red/high severity concept down to 1=green)
rule = ColorScaleRule(start_type="min", start_color="63BE7B",
                       end_type="max", end_color="F8696B")
ws.conditional_formatting.add(f"A2:A{1+len(RATING_SCALES)}", rule)

# ------------------------------------------------------------------ FMEA ---
ws = wb.create_sheet("FMEA")
fmea_headers = ["ID", "Category", "Failure Mode", "Description", "Root Cause / Mechanism",
                 "Effect if Undetected", "S", "O", "Detection Mechanism (current controls)",
                 "D", "RPN", "Phase-1 Instrumentation Signal", "Mitigation / Design Control"]
for c, h in enumerate(fmea_headers, start=1):
    cell = ws.cell(row=1, column=c, value=h)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = WRAP
    cell.border = BORDER
ws.freeze_panes = "A2"

cat_name = dict(CATEGORIES)
row_i = 2
current_cat = None
rpn_col_letters = []
for rec in ROWS:
    (rid, cat, fm, desc, root, effect, S, O, det_mech, D, signal, mitig) = rec
    if cat != current_cat:
        # section header row
        label = f"{cat}. {cat_name[cat]}"
        ws.cell(row=row_i, column=1, value=label)
        ws.merge_cells(start_row=row_i, start_column=1, end_row=row_i, end_column=13)
        cell = ws.cell(row=row_i, column=1)
        cell.font = SECTION_FONT
        cell.fill = SECTION_FILL
        cell.alignment = Alignment(vertical="center")
        ws.row_dimensions[row_i].height = 18
        row_i += 1
        current_cat = cat
    vals = [rid, cat, fm, desc, root, effect, S, O, det_mech, D, None, signal, mitig]
    for c, v in enumerate(vals, start=1):
        cell = ws.cell(row=row_i, column=c, value=v)
        cell.font = Font(name=FONT, size=10)
        cell.alignment = WRAP
        cell.border = BORDER
    # RPN live formula = S * O * D  -> columns G(7), H(8), J(10) -> K(11)
    ws.cell(row=row_i, column=11, value=f"=G{row_i}*H{row_i}*J{row_i}")
    ws.cell(row=row_i, column=11).font = Font(name=FONT, size=10, bold=True)
    ws.cell(row=row_i, column=11).border = BORDER
    ws.row_dimensions[row_i].height = 60
    rpn_col_letters.append(row_i)
    row_i += 1

last_row = row_i - 1
widths = {
    "A": 6, "B": 9, "C": 26, "D": 34, "E": 30, "F": 30, "G": 5, "H": 5,
    "I": 30, "J": 5, "K": 8, "L": 32, "M": 34,
}
for col, w in widths.items():
    ws.column_dimensions[col].width = w

# Conditional color scale on RPN column, data rows only (skip header rows by applying to whole
# range -- header/section rows have no numeric value there so they're unaffected)
rule = ColorScaleRule(start_type="min", start_color="63BE7B",
                       mid_type="percentile", mid_value=50, mid_color="FFEB84",
                       end_type="max", end_color="F8696B")
ws.conditional_formatting.add(f"K2:K{last_row}", rule)

# ------------------------------------------------------------- PRIORITY SUMMARY ---
ws = wb.create_sheet("Priority Summary")
ps_headers = ["Category", "# Failure Modes", "Avg RPN", "Max RPN",
              "Instrumentation Priority (Phase 1)"]
for c, h in enumerate(ps_headers, start=1):
    cell = ws.cell(row=1, column=c, value=h)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = WRAP
    cell.border = BORDER

cat_letter_map = {name: letter for letter, name in [(l, n) for l, n in CATEGORIES]}
# Build formulas referencing FMEA sheet ranges per category using AVERAGEIF/MAXIFS-free approach:
# use SUMPRODUCT-based AVERAGEIF/MAXIF via helper: simpler to use AVERAGEIFS/MAXIFS (post-2007,
# needs _xlfn prefix) -- instead use SUMIF/COUNTIF (2007-era, safe) and MAX with array via
# SUMPRODUCT-free approach: use MAXIFS is risky, so compute via helper columns instead.

# Simplest robust approach given LibreOffice constraints: precompute row ranges per category
# in Python (since categories are contiguous blocks in the FMEA sheet) and reference the
# actual data row span with AVERAGE/MAX/COUNT over that span (excludes the section header row
# automatically since RPN there is blank).
# Walk the sheet rows written above to find each category's first/last data row directly
starts = {}
ends = {}
row_i = 2
current_cat = None
for rec in ROWS:
    cat = rec[1]
    if cat != current_cat:
        row_i += 1  # section header row for this category
        starts[cat] = row_i  # first data row for this category
        current_cat = cat
    ends[cat] = row_i  # keep advancing; last write wins = last data row
    row_i += 1

for i, (full_name, n_modes, avg_rpn, max_rpn, priority) in enumerate(PRIORITY_SUMMARY, start=2):
    letter = full_name.split(".")[0]
    s, e = starts[letter], ends[letter]
    ws.cell(row=i, column=1, value=full_name)
    ws.cell(row=i, column=2, value=f"=COUNTIF(FMEA!$B${2}:$B${last_row},\"{letter}\")")
    ws.cell(row=i, column=3, value=f"=ROUND(AVERAGE(FMEA!K{s}:K{e}),0)")
    ws.cell(row=i, column=4, value=f"=MAX(FMEA!K{s}:K{e})")
    ws.cell(row=i, column=5, value=priority)
    for c in range(1, 6):
        cell = ws.cell(row=i, column=c)
        cell.font = Font(name=FONT, size=10)
        cell.alignment = WRAP
        cell.border = BORDER
    ws.row_dimensions[i].height = 30

# TOTAL row
total_row = 2 + len(PRIORITY_SUMMARY)
ws.cell(row=total_row, column=1, value="TOTAL").font = Font(name=FONT, size=10, bold=True)
ws.cell(row=total_row, column=2, value=f"=SUM(B2:B{total_row-1})")
ws.cell(row=total_row, column=3, value=f"=ROUND(AVERAGE(FMEA!K2:K{last_row}),0)")
ws.cell(row=total_row, column=4, value=f"=MAX(FMEA!K2:K{last_row})")
for c in range(1, 5):
    ws.cell(row=total_row, column=c).font = Font(name=FONT, size=10, bold=True)
    ws.cell(row=total_row, column=c).border = BORDER

ws.freeze_panes = "A2"
widths = {"A": 34, "B": 16, "C": 12, "D": 12, "E": 60}
for col, w in widths.items():
    ws.column_dimensions[col].width = w

rule2 = ColorScaleRule(start_type="min", start_color="63BE7B",
                        mid_type="percentile", mid_value=50, mid_color="FFEB84",
                        end_type="max", end_color="F8696B")
ws.conditional_formatting.add(f"C2:D{total_row}", rule2)

wb.save("bathtub_phase0_fmea.xlsx")
print("saved. last_row(FMEA)=", last_row, "starts=", starts, "ends=", ends)
