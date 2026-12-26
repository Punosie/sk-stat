"""File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results."""
from __future__ import annotations

import base64
import csv
import io
import math
import zipfile
from datetime import date, datetime

from opstat_engine import __version__, longform
from opstat_engine.limits import _RATIO_MIN_SIZE, MAX_ZIP_MEMBERS, MAX_ZIP_RATIO, MAX_ZIP_UNCOMPRESSED, check_cells
from opstat_engine.limits import MAX_UPLOAD_BYTES as MAX_BYTES

TEXT_EXT = {"csv", "tsv", "txt", "tab", "dat"}
EXCEL_EXT = {"xlsx", "xlsm"}


def _cell_text(v) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            return ""
        return str(int(v)) if v.is_integer() else f"{v:.12g}"
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    return str(v).strip()


def _is_number(s: str) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False


def _trim(rows: list[list[str]]) -> list[list[str]]:
    """Drop trailing empty cells, leading/trailing empty rows and fully empty columns.
    Empty rows in the middle are kept: they separate blocks (environments, characters)."""
    rows = [list(r) for r in rows]
    for r in rows:
        while r and r[-1] == "":
            r.pop()
    while rows and not rows[0]:
        rows.pop(0)
    while rows and not rows[-1]:
        rows.pop()
    if not rows:
        return rows
    ncol = max(len(r) for r in rows)
    keep = [j for j in range(ncol) if any(j < len(r) and r[j] != "" for r in rows)]
    out = []
    for r in rows:
        out.append([r[j] if j < len(r) else "" for j in keep] if r else [])
    for r in out:
        while r and r[-1] == "":
            r.pop()
    return out


def _sniff_rows(text: str) -> list[list[str]]:
    lines = text.splitlines()
    sample = "\n".join(l for l in lines[:50] if l.strip())
    if "\t" in sample:
        delim = "\t"
    else:
        try:
            delim = csv.Sniffer().sniff(sample, delimiters=",;|").delimiter
        except csv.Error:
            delim = None
    if delim is None:
        return [l.split() for l in lines]
    return [[c.strip() for c in row] for row in csv.reader(lines, delimiter=delim)]


def _decode(raw: bytes) -> str:
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ValueError("Could not read the file's text encoding; save it as UTF-8 CSV.")


def _check_xlsx_zip(raw: bytes) -> None:
    """Reject non-zip data and zip bombs before openpyxl unpacks anything."""
    try:
        zf = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile:
        raise ValueError("This does not look like a valid Excel (.xlsx) file.") from None
    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_ZIP_MEMBERS:
            raise ValueError("This Excel file has an unusual structure and was rejected. Save it again as .xlsx or .csv.")
        total = sum(i.file_size for i in infos)
        too_dense = any(i.file_size > _RATIO_MIN_SIZE and i.file_size > MAX_ZIP_RATIO * max(1, i.compress_size)
                        for i in infos)
        if total > MAX_ZIP_UNCOMPRESSED or too_dense:
            raise ValueError("This Excel file expands to an unreasonable size and was rejected. Save the data as a "
                             "plain .csv file and upload that.")


def parse_upload(filename: str, content_b64: str, sheet: str | None = None) -> dict:
    """Return the file as a grid of strings plus layout guesses for the UI."""
    try:
        raw = base64.b64decode(content_b64, validate=True)
    except (ValueError, TypeError):
        raise ValueError("The uploaded file could not be decoded.") from None
    if len(raw) > MAX_BYTES:
        raise ValueError(f"File is larger than {MAX_BYTES // (1024 * 1024)} MB.")
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    sheets: list[str] = []
    if ext in EXCEL_EXT:
        from openpyxl import load_workbook
        _check_xlsx_zip(raw)
        try:
            wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        except Exception:
            raise ValueError("This does not look like a valid Excel (.xlsx) file.") from None
        sheets = wb.sheetnames
        name = sheet if sheet in sheets else sheets[0]
        rows = []
        n_cells = 0
        for r in wb[name].iter_rows(values_only=True):
            # padded/formatted empty cells must not count towards the cap
            n_cells += sum(1 for v in r if v is not None and v != "")
            check_cells(n_cells)
            rows.append([_cell_text(v) for v in r])
        wb.close()
        sheet = name
    elif ext == "xls":
        raise ValueError("Old .xls files are not supported. In Excel use Save As → .xlsx or .csv, then upload again.")
    elif ext in TEXT_EXT or ext == "":
        rows = _sniff_rows(_decode(raw))
        sheet = None
    else:
        raise ValueError(f"Unsupported file type '.{ext}'. Upload .csv, .tsv, .txt or .xlsx.")
    rows = _trim(rows)
    check_cells(sum(len(r) for r in rows))
    if not rows:
        raise ValueError("The file (or sheet) is empty.")
    filled = [r for r in rows if r]
    first = filled[0]
    rest = filled[1:]
    header = bool(rest) and any(c and not _is_number(c) for c in first) and \
        sum(_is_number(c) for r in rest[:5] for c in r if c) >= 0.6 * max(1, sum(1 for r in rest[:5] for c in r if c))
    # one block per character (blank row between), each under a line with only its name: those lines are names the
    # analysis reads, not a heading row to leave out
    blocks, cur = [], []
    for r in rows:
        if r:
            cur.append(r)
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    named_blocks = len(blocks) > 1 and all(
        len(b) > 1 and len([c for c in b[0] if c]) == 1 and not _is_number(next(c for c in b[0] if c)) for b in blocks)
    if named_blocks:
        header = False
    body = rest if header else filled
    label_col = bool(body) and sum(1 for r in body if r and r[0] and not _is_number(r[0])) >= 0.6 * len(body) \
        and any(len(r) > 1 for r in body)
    try:
        plots = longform.parse("\n".join("\t".join(r) for r in rows))
        long_ = plots is not None and not plots.side     # a labelled grid keeps the usual import
    except ValueError:
        long_ = False
    return {
        "sheets": sheets,
        "sheet": sheet,
        "rows": rows,
        "n_rows": len(filled),
        "n_cols": max(len(r) for r in filled),
        "header_guess": header,
        "label_col_guess": label_col,
        "long_guess": long_,
    }


# ---------------------------------------------------------------- Excel export
# the colours of the site (static/app.css)
GREEN, INK, MUTED, BAND, LINE = "14693F", "13251D", "51625A", "F4F7F5", "D5DFD9"
LABEL_FILL, VALUE_FILL, WARN_FILL, WARN_TEXT = "FFF3D1", "DFEEE5", "FFF3D1", "7A4B00"
P_COLUMNS = ("p-value", "p value", "adjusted p value", "p (approx.)", "p (normal approx.)", "p (exact)", "p")
SIG_COLUMNS = ("sig.", "summary", "sig. of r_p", "sig. (bi ≠ 1)")


def _as_number(v):
    """Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Excel can format them."""
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float)):
        return v
    s = str(v).strip()
    try:
        return float(s) if s and s.lower() not in ("nan", "inf", "-inf") else v
    except ValueError:
        return v


def _number_format(v, column: str) -> str:
    col = column.strip().lower()
    if isinstance(v, int) and not isinstance(v, bool):
        return "0"
    a = abs(v)
    if col in P_COLUMNS or col.startswith("p-value") or col.startswith("adjusted p"):
        return "0.0000E+00" if 0 < a < 1e-4 else "0.0000"
    if a != 0 and a < 1e-4:
        return "0.0000E+00"                    # 4 decimals of mantissa: >= 4 significant digits
    if float(v).is_integer():
        return "#,##0" if a >= 1e4 else "0"
    if a >= 1e4:
        return "#,##0.0000"
    if a < 1:                                  # keep at least 4 significant digits, as on screen
        return "0." + "0" * min(8, max(4, 3 - math.floor(math.log10(a))))
    return "0.0000"


def _text_format(text: str) -> str:
    """Number format that keeps the decimals of a cell already rounded for display ('25.30' -> '0.00')."""
    t = text.strip().lower()
    if "e" in t:
        return "0.0000E+00"
    d = len(t.partition(".")[2])
    return "0." + "0" * d if d else "0"


RESULT_NOTICE = ("Computed by SK Stat {v}. Results are provided as is, without any claim of accuracy \u2014 "
                 "verify before use in research or publication. See the Disclaimer (https://sk-stat.vercel.app/disclaimer). "
                 "Analysed with SK Stat v{v} (https://sk-stat.vercel.app). How to cite: https://sk-stat.vercel.app/cite")


FORMULA_START = ("=", "+", "-", "@", "\t", "\r")


def _neutralise_formulas(wb) -> None:
    """Text from the user (treatment names, headings, notes) must never run as a formula when the workbook is opened:
    a name such as '=HYPERLINK(...)' is kept as the literal text. SK Stat itself writes no formulas."""
    for sheet in wb.worksheets:
        for row in sheet.iter_rows():
            for cell in row:
                if cell.data_type == "f":
                    cell.data_type = "s"


def export_xlsx(result: dict, charts: list[dict] | None = None, inputs: list[list[str]] | None = None,
                module: str | None = None, decimals: int = 4) -> bytes:
    """Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs as images, in the order
    shown on screen) and an Input data sheet with the settings and data that produced it."""
    from openpyxl import Workbook
    from openpyxl.drawing.image import Image as XLImage
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.pagebreak import Break

    title = result.get("title", "Results")
    wb = Workbook()
    wb.properties.title = title
    wb.properties.creator = "SK Stat"
    ws = wb.active
    ws.title = "Results"
    ws.sheet_view.showGridLines = False
    thin = Side(style="thin", color=LINE)
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    # ruled like a thesis table: a heavy line above the headings and below the last row, a thin one under the headings
    rule, hair = Side(style="medium", color=INK), Side(style="thin", color=INK)
    note_fill = PatternFill("solid", fgColor=BAND)
    warn_fill = PatternFill("solid", fgColor=WARN_FILL)
    starts: list[int] = []                         # first row of each table with its heading and graph
    labels: list[tuple[int, str]] = []             # first-column cells, wrapped once the widths are known
    widths: dict[int, float] = {}
    max_cols = max([len(s.get("columns", [])) for s in result.get("sections", []) if s.get("type") == "table"] or [6])
    span = max(6, max_cols)

    def width(col, text, cap=42):
        longest = max((len(part) for part in str(text).split("\n")), default=0)
        widths[col] = max(widths.get(col, 9), min(cap, longest * 1.1 + 2))

    ws.cell(row=1, column=1, value="SK Stat — statistics for agricultural research").font = Font(size=9, color=MUTED)
    c = ws.cell(row=2, column=1, value=title)
    c.font = Font(size=16, bold=True, color=INK)
    meta = f"Generated {datetime.now():%d %b %Y, %H:%M}" + (f"  ·  Analysis: {module}" if module else "")
    ws.cell(row=3, column=1, value=meta).font = Font(size=9, italic=True, color=MUTED)
    ws.cell(row=4, column=1, value=RESULT_NOTICE.format(v=__version__)).font = Font(size=9, italic=True, color=MUTED)
    for col in range(1, span + 1):
        ws.cell(row=5, column=col).border = Border(top=Side(style="medium", color=GREEN))
    row = 6
    images = {}
    for ch in charts or []:
        images.setdefault(int(ch.get("i", -1)), []).append(ch)

    def put_images(i):
        nonlocal row
        for ch in images.get(i, []):
            try:
                img = XLImage(io.BytesIO(base64.b64decode(ch["png"])))
            except Exception:
                continue
            w, h = float(ch.get("w") or img.width), float(ch.get("h") or img.height)
            scale = min(1.0, 680 / w)
            img.width, img.height = int(w * scale), int(h * scale)
            if ch.get("title"):
                ws.cell(row=row, column=1, value=ch["title"]).font = Font(size=12, bold=True, color=INK)
                row += 1
            ws.add_image(img, f"A{row}")
            row += math.ceil(img.height / 20) + 2

    for idx, s in enumerate(result.get("sections", [])):
        kind = s.get("type")
        if kind == "table":
            cols = s.get("columns", [])
            numeric = {j for j in range(2, len(cols) + 1)
                       if any(isinstance(_as_number(r[j - 1]), (int, float)) for r in s.get("rows", []) if len(r) >= j)}
            starts.append(row)
            h = ws.cell(row=row, column=1, value=s.get("heading", ""))
            h.font = Font(size=12, bold=True, color=INK)
            row += 1
            put_images(idx)                        # the graph of a mean comparison: under the heading, above the table
            for j, col in enumerate(cols, 1):
                cell = ws.cell(row=row, column=j, value=col)
                cell.font = Font(bold=True, color=INK)
                cell.border = Border(top=rule, bottom=hair)
                cell.alignment = Alignment(horizontal="left" if j == 1 else "right" if j in numeric else "center",
                                           vertical="center", wrap_text=True)
                width(j, col, cap=24)
            ws.row_dimensions[row].height = 30 if any(len(str(c)) > 14 for c in cols) else 18
            row += 1
            for n, r in enumerate(s.get("rows", [])):
                last = n == len(s["rows"]) - 1
                for j, v in enumerate(r, 1):
                    colname = str(cols[j - 1]) if j - 1 < len(cols) else ""
                    val = _as_number(v) if j > 1 else v
                    cell = ws.cell(row=row, column=j, value=val)
                    cell.border = Border(bottom=rule if last else thin)
                    if j == 1:
                        cell.font = Font(color=INK)
                        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
                        labels.append((row, str(v)))
                    elif colname.strip().lower() in SIG_COLUMNS or colname.strip().lower() == "group":
                        sv = str(v)
                        cell.alignment = Alignment(horizontal="center")
                        cell.font = Font(bold=sv not in ("NS", "ns", ""),
                                         color=MUTED if sv in ("NS", "ns") else GREEN)
                    elif isinstance(val, (int, float)) and not isinstance(val, bool):
                        cell.number_format = _text_format(v) if decimals in (2, 3) and isinstance(v, str) \
                            else _number_format(val, colname)
                        cell.alignment = Alignment(horizontal="right")
                    else:
                        cell.alignment = Alignment(horizontal="right" if j in numeric else "center")
                        if v == "NS":                              # C.D. of a non-significant effect
                            cell.font = Font(color=MUTED)
                    width(j, v if not isinstance(val, float) else f"{val:,.4f}")
                row += 1
            row += 1
        elif kind == "chart":
            put_images(idx)
        elif kind == "note":
            warn = "warning" in str(s.get("heading") or "").lower()
            text = (f"{s['heading']}: " if s.get("heading") else "") + s.get("text", "")
            cell = ws.cell(row=row, column=1, value=text)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.font = Font(size=10, italic=not warn, bold=warn, color=WARN_TEXT if warn else MUTED)
            for col in range(1, span + 1):
                ws.cell(row=row, column=col).fill = warn_fill if warn else note_fill
            ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=span)
            total = sum(widths.get(col, 10) for col in range(1, span + 1)) or 80
            ws.row_dimensions[row].height = 15 * max(1, math.ceil(len(text) / max(40, total * 1.05))) + 4
            row += 2
    ws.cell(row=row + 1, column=1, value="Prepared with SK Stat. SE(m), SE(d) and C.D. follow the conventions of "
            "Indian agricultural theses.").font = Font(size=8, italic=True, color=MUTED)
    widths[1] = max(widths.get(1, 12), 14)
    for col, w in widths.items():
        ws.column_dimensions[get_column_letter(col)].width = w
    for r, text in labels:                         # a long label takes a second line instead of being cut off
        lines = math.ceil(len(text) * 1.05 / widths[1])
        if lines > 1:
            ws.row_dimensions[r].height = 15 * lines
    # the notice wraps over the table's width: on one line it made the printed page tiny
    ws.merge_cells(start_row=4, start_column=1, end_row=4, end_column=span)
    ws["A4"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[4].height = 13 * math.ceil(len(ws["A4"].value) / (sum(widths.get(c, 9) for c in range(1, span + 1)) * 1.1))
    ws.page_setup.orientation = "landscape" if max_cols > 8 else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.5
    # a heading, its graph and its table stay on one printed page when they fit on one (sizes in points)
    across, down = (842, 595) if max_cols > 8 else (595, 842)
    sheet_width = sum((7 * widths.get(c, 9) + 5) * 0.75 for c in range(1, max(widths) + 1))
    page = (down - 2 * 72 * ws.page_margins.top) / min(1.0, (across - 72) / sheet_width) * 0.97
    def tall(a, b):
        return sum((ws.row_dimensions[r].height or 15) for r in range(a, b))
    top = 1
    for a, b in zip(starts, starts[1:] + [row]):
        if a > top and tall(top, b) > page and tall(a, b) <= page:
            ws.row_breaks.append(Break(id=a - 1))
            top = a
        while tall(top, b) > page:                 # longer than a page: Excel breaks it by itself
            used = 0
            while used <= page:
                used += ws.row_dimensions[top].height or 15
                top += 1
    ws.print_options.horizontalCentered = True
    ws.oddFooter.left.text = "SK Stat"
    ws.oddFooter.center.text = title[:80]
    ws.oddFooter.right.text = "Page &P of &N"

    if inputs:
        wi = wb.create_sheet("Input data")
        wi.sheet_view.showGridLines = False
        wi.cell(row=1, column=1, value=f"Input for: {title}").font = Font(size=13, bold=True, color=INK)
        r = 3
        for label, value in inputs:
            lab = wi.cell(row=r, column=1, value=str(label))
            lab.font = Font(bold=True, color=INK)
            lab.alignment = Alignment(vertical="top")
            text = str(value)
            if "\n" in text.strip() or "\t" in text:
                r0 = r
                for line in text.replace("\r", "").strip("\n").split("\n"):
                    cells = line.split("\t") if "\t" in line else (line.split(",") if "," in line else line.split())
                    for j, v in enumerate(cells, 2):
                        cell = wi.cell(row=r, column=j, value=_as_number(v.strip()) if v.strip() else None)
                        cell.border = box if line.strip() else Border()
                    r += 1
                r = max(r, r0 + 1) + 1
            else:
                wi.cell(row=r, column=2, value=_as_number(text))
                r += 1
        wi.column_dimensions["A"].width = 38
        for col in range(2, 40):
            wi.column_dimensions[get_column_letter(col)].width = 11
    _neutralise_formulas(wb)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ---------------------------------------------------------------- standard data sheet (template)
TEMPLATE_EXAMPLE = (["Nitrogen", "Variety", "Replication", "Yield", "Plant height"],
                    [["N0", "V1", 1, 20, 85], ["N0", "V1", 2, 22, 88], ["N0", "V1", 3, 21, 86],
                     ["N0", "V2", 1, 24, 90], ["N0", "V2", 2, 25, 92], ["N0", "V2", 3, 23, 89],
                     ["N0", "V3", 1, 27, 95], ["N0", "V3", 2, 26, 94], ["N0", "V3", 3, 28, 97],
                     ["N60", "V1", 1, 22, 91], ["N60", "V1", 2, 23, 93], ["N60", "V1", 3, 21, 90],
                     ["N60", "V2", 1, 29, 99], ["N60", "V2", 2, 30, 101], ["N60", "V2", 3, 28, 98],
                     ["N60", "V3", 1, 33, 104], ["N60", "V3", 2, 31, 102], ["N60", "V3", 3, 32, 105]])
TEMPLATE_RULES = [
    "One row per plot (experimental unit).",
    "Columns from left to right: the factor columns (one 'Treatment' column for a single-factor trial, up to three "
    "factors), then the Replication column, then one column per character.",
    "Head the replication column Replication (Rep, Block or Replica also work): every column to its left is a label, "
    "every column to its right is a character.",
    "Factor levels may be words or numbers (V1, N0, 40 ...). They appear in the results in the order they first "
    "appear in the sheet.",
    "A label may be written only on the first row of its group (or in merged cells): the blank cells below it take "
    "the label above.",
    "Missing plot: leave the character cell blank or type * (NA, -, . and ? are read as missing too).",
    "Numbers only in the character columns. A word or note there (such as 'dead' or '12 approx') is reported with its "
    "cell, for example 'Cell D7', so you can fix it: no column is left out.",
    "Decimals: a point (25.5) or a decimal comma (25,5) both work, and ';'-separated text from Excel set to a European "
    "language is read too. Do not type thousands separators (1,500).",
    "Keep the heading row: the headings become the factor and character names in the results.",
    "Split plot designs: main-plot factor first, then sub-plot factor, then sub-sub-plot factor.",
    "Several characters: add one column per character; the designs, stability and the pooled analysis report each "
    "character in turn, and genetic parameters, correlations, path analysis and D² use all columns together. For "
    "stability and the pooled analysis put an Environment (Location / Year) column after Genotype.",
    "Prefer the usual table (one row per treatment, one column per replication)? For several characters paste one "
    "table per character, each under a line with its name, with a blank line between them (see the 'Table layout' "
    "sheet). Never put characters side by side in one table: the extra columns would be read as replications. This "
    "also works for the Latin square (one value grid per character, one letter grid), Line x Tester (one crosses "
    "block, and one parents block, per character) and the diallel.",
    "Augmented block design: Block, Entry, then one column per character, one row per plot (no Replication column).",
    "Data in another layout (Prism grouped table, characters side by side)? "
    "Use 'Convert data to template' in SK Stat to turn it into this sheet.",
    "Upload the file as .xlsx, .csv or .txt, up to 3 MB. For a bigger workbook, save only this sheet (or save it as "
    ".csv) first.",
]
TEMPLATE_DESIGNS = [
    ["CRD (one factor)", "Treatment", "Repeat number 1, 2, 3 ...", "CRD, One-way ANOVA, Kruskal-Wallis, quick paste"],
    ["RBD (one factor)", "Treatment", "Block number", "RBD, RBD with missing plots, quick paste"],
    ["Factorial in CRD / RBD", "Factor A, Factor B (, Factor C)", "Repeat / block number", "Factorial, quick paste"],
    ["Two-way ANOVA (Prism)", "Row factor, Column factor", "Replicate number", "Two-way ANOVA"],
    ["Split plot", "Main plot factor, Sub plot factor", "Block number", "Split Plot Design"],
    ["Strip plot", "Horizontal factor, Vertical factor", "Block number", "Strip Plot Design"],
    ["Split-split plot", "Main, Sub, Sub-sub plot factors", "Block number", "Split-Split Plot Design"],
    ["Genetics (thesis set)", "Genotype", "Block number", "Genetic Parameters, Correlations, Path, D², Thesis set"],
    ["Stability / pooled over environments", "Genotype, Environment (Location / Year)", "Block number",
     "Stability (Eberhart & Russell), AMMI, GGE Biplot, Pooled RBD"],
    ["Augmented block design", "Block, Entry (checks repeat in every block)", "— (no Replication column)",
     "Augmented Block Design"],
    ["Control, contrasts or doses", "Treatment (the doses as numbers for a dose trend)", "Repeat / block number",
     "Dunnett's Test, Treatment Contrasts, Dose Trend"],
    ["Trial with a covariate", "Treatment", "Repeat / block number (then the covariate, then the character)", "ANCOVA"],
    ["Same plots measured several times", "Treatment", "Plot or block number (then one column per time, such as 30 DAS)",
     "Repeated Measures ANOVA"],
    ["Alpha lattice", "Replication, Block, Genotype (in this order)", "Replication is the first column", "Alpha Lattice Design"],
]


def table_layout_example() -> list[list]:
    """TEMPLATE_EXAMPLE in the usual table layout: one block per character (rows = treatment combinations, columns =
    replications) under its name, a blank row between blocks."""
    cols, rows = TEMPLATE_EXAMPLE
    rep = cols.index("Replication")
    combos = list(dict.fromkeys(tuple(r[:rep]) for r in rows))
    reps = list(dict.fromkeys(r[rep] for r in rows))
    out = []
    for k, ch in enumerate(cols[rep + 1:]):
        if out:
            out.append([])
        out.append([ch])
        for c in combos:
            out.append([next(r[rep + 1 + k] for r in rows if tuple(r[:rep]) == c and r[rep] == rp) for rp in reps])
    return out


TEMPLATE_BLANK = ["Factor A", "Factor B", "Replication", "Character 1", "Character 2"]


def data_sheet_xlsx(columns: list[str] | None = None, rows: list[list] | None = None, blank: bool = False) -> bytes:
    """The standard data sheet as a workbook: 'Data' (ready to upload) and 'How to fill'. Without data it holds
    a worked example to overwrite, or only the headings when blank."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.pagebreak import Break

    columns_given = bool(columns)
    columns, rows = (columns, rows) if columns else (TEMPLATE_BLANK, []) if blank else TEMPLATE_EXAMPLE
    rep = next((j for j, c in enumerate(columns) if str(c).strip().lower().startswith(("rep", "block", "replica"))),
               len(columns) - 2)
    wb = Workbook()
    wb.properties.title = "SK Stat data sheet"
    wb.properties.creator = "SK Stat"
    ws = wb.active
    ws.title = "Data"
    thin = Side(style="thin", color=LINE)
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    label_fill, value_fill = PatternFill("solid", fgColor=LABEL_FILL), PatternFill("solid", fgColor=VALUE_FILL)
    for j, col in enumerate(columns, 1):
        c = ws.cell(row=1, column=j, value=col)
        c.font = Font(bold=True, color=INK)
        c.fill = label_fill if j - 1 <= rep else value_fill
        c.border = box
        c.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[c.column_letter].width = max(12, min(30, len(str(col)) * 1.2 + 4))
    for i, r in enumerate(rows, 2):
        for j, v in enumerate(r, 1):
            c = ws.cell(row=i, column=j, value=_as_number(v) if v not in ("", None) else None)
            c.border = box
            if j - 1 <= rep:
                c.fill = PatternFill("solid", fgColor="FFFBEF")
    ws.freeze_panes = "A2"

    if not columns_given and not blank:
        # nothing but the tables on this sheet, so it uploads as it is (the rules on 'How to fill' explain it)
        tl = wb.create_sheet("Table layout")
        for i, r in enumerate(table_layout_example(), 1):
            for j, v in enumerate(r, 1):
                c = tl.cell(row=i, column=j, value=_as_number(v) if not isinstance(v, str) or len(r) > 1 else v)
                if len(r) == 1:
                    c.font = Font(bold=True, color=INK)

    how = wb.create_sheet("How to fill")
    how.sheet_view.showGridLines = False
    how.column_dimensions["A"].width = 4
    for col, w in zip("BCDE", (26, 34, 26, 44)):
        how.column_dimensions[col].width = w
    how["B1"] = "SK Stat standard data sheet"
    how["B1"].font = Font(size=16, bold=True, color=INK)
    how["B2"] = "Fill the 'Data' sheet, then upload it (or copy and paste it) into any analysis in SK Stat."
    how["B2"].font = Font(italic=True, color=MUTED)
    row = 4
    for n, rule in enumerate(TEMPLATE_RULES, 1):
        no = how.cell(row=row, column=1, value=n)
        no.font = Font(bold=True, color=GREEN)
        no.alignment = Alignment(vertical="top")
        how.merge_cells(start_row=row, start_column=2, end_row=row, end_column=5)
        c = how.cell(row=row, column=2, value=rule)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        how.row_dimensions[row].height = 15 * (1 + len(rule) // 120)
        row += 1
    row += 1
    how.row_breaks.append(Break(id=row - 1))
    how.cell(row=row, column=2, value="Which columns for which design").font = Font(size=12, bold=True, color=INK)
    row += 1
    for j, h in enumerate(["Design", "Factor columns (in this order)", "Replication column holds", "SK Stat analysis"], 2):
        c = how.cell(row=row, column=j, value=h)
        c.font = Font(bold=True, color=INK)
        c.fill = value_fill
        c.border = box
    for d in TEMPLATE_DESIGNS:
        row += 1
        for j, v in enumerate(d, 2):
            c = how.cell(row=row, column=j, value=v)
            c.border = box
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for sheet in wb.worksheets:                    # prints on the width of an A4 page, with the headings on every page
        sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
        sheet.page_setup.fitToWidth, sheet.page_setup.fitToHeight = 1, 0
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "1:1"
    how.page_setup.orientation = "landscape"
    _neutralise_formulas(wb)
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()
