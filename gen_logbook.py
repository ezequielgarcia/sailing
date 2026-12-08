#!/usr/bin/env python3
"""Build index.html (the GitHub Pages site) from the logbook CSV."""
import csv, html

SRC = "Logbook_RYA_Ezequiel_Completo.csv"
OUT = "index.html"

with open(SRC, newline="", encoding="utf-8") as f:
    rows = list(csv.reader(f))

# The CSV holds the entries first, then blank-line separated sections that
# start with a marker row (SUMMARY, COURSES) followed by a header row.
sections = {"entries": []}
current = "entries"
for r in rows[1:]:
    if not any(c.strip() for c in r):
        current = None
        continue
    marker = r[0].strip().upper()
    if marker in ("SUMMARY", "COURSES"):
        current = marker.lower()
        sections[current] = []
        continue
    if current:
        sections[current].append(r)

entries = sections["entries"]
summary = sections.get("summary", [])[1:]   # drop header row
courses = sections.get("courses", [])[1:]


def esc(s):
    return html.escape(s or "")


def num(x):
    try:
        v = float(x)
    except ValueError:
        return esc(x)
    return str(int(v)) if v == int(v) else str(v)


sum_lookup = {}
notes_text = ""
for r in summary:
    key = r[0].strip().lower()
    if key == "notes":
        notes_text = r[1] if len(r) > 1 else ""
    elif len(r) > 1:
        sum_lookup[key] = r[1].strip()

# RYA personal log layout: date, vessel, type and LOA, passage, distance,
# night hours, tidal, capacity. Remarks stay in the CSV only.
entry_html = []
for r in entries:
    date, vessel, size, route, dist, night, tidal, role, _remarks = (r + [""] * 9)[:9]
    night = "" if num(night) == "0" else num(night)
    entry_html.append(f"""
      <tr>
        <td class="nw">{esc(date)}</td>
        <td>{esc(vessel)}</td>
        <td class="dim">{esc(size.replace(" (Monohull)", ""))}</td>
        <td>{esc(route)}</td>
        <td class="n">{num(dist)}</td>
        <td class="n">{night}</td>
        <td>{esc(tidal)}</td>
        <td>{esc(role)}</td>
      </tr>""")

course_html = "".join(
    f"""
      <tr><td class="nw">{esc(d)}</td><td>{esc(n)}</td><td class="dim">{esc(b)}</td></tr>"""
    for d, n, b, _ in ((r + [""] * 4)[:4] for r in courses)
)

g = lambda k: esc(sum_lookup.get(k, ""))
totals = (f'{g("total miles (nm)")} NM &middot; {g("tidal miles")} NM tidal &middot; '
          f'{g("night hours")} night hours &middot; {g("days afloat")} days afloat')

doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sailing Logbook - Ezequiel Garcia</title>
<style>
  @page {{ size: A4 portrait; margin: 14mm; }}
  body {{ font: 13px/1.45 -apple-system, "Helvetica Neue", Arial, sans-serif; color: #111;
    margin: 0 auto; padding: 40px 20px 60px; max-width: 920px; }}
  h1 {{ font-size: 20px; font-weight: 600; margin: 0; }}
  .sub {{ color: #666; margin: 2px 0 0; }}
  h2 {{ font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: .08em;
    color: #666; margin: 34px 0 6px; }}
  .scroll {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }}
  th {{ font-size: 11px; font-weight: 600; text-align: left; color: #666;
    padding: 5px 10px 5px 0; border-bottom: 1px solid #111; white-space: nowrap; }}
  td {{ padding: 5px 10px 5px 0; border-bottom: 1px solid #e6e6e6; vertical-align: top; }}
  tfoot td {{ border-bottom: 0; border-top: 1px solid #111; font-weight: 600; }}
  .n {{ text-align: right; }}
  .nw {{ white-space: nowrap; }}
  .dim {{ color: #666; }}
  .note {{ color: #666; font-size: 12px; margin: 10px 0 0; }}
  @media print {{
    body {{ font-size: 8.5px; padding: 0; max-width: none; }}
    h1 {{ font-size: 15px; }} h2, th {{ font-size: 7.5px; }} .note {{ font-size: 8px; }}
    td, th {{ padding: 3px 8px 3px 0; }}
    tr {{ page-break-inside: avoid; }}
  }}
</style>
</head>
<body>
  <h1>Sailing Logbook</h1>
  <p class="sub">Ezequiel Garcia &middot; {totals}</p>

  <h2>Courses and certificates</h2>
  <table>
    <tbody>{course_html}
    </tbody>
  </table>

  <h2>Personal log</h2>
  <div class="scroll">
  <table>
    <thead>
      <tr>
        <th>Date</th><th>Vessel</th><th>LOA / Type</th><th>Passage</th>
        <th class="n">Miles</th><th class="n">Night hrs</th><th>Tidal</th><th>Capacity</th>
      </tr>
    </thead>
    <tbody>{''.join(entry_html)}
    </tbody>
    <tfoot>
      <tr><td colspan="4">Total</td><td class="n">{g("total miles (nm)")}</td><td class="n">{g("night hours")}</td><td colspan="2"></td></tr>
    </tfoot>
  </table>
  </div>
  <p class="note">{esc(notes_text)}</p>
</body>
</html>"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(doc)
print("wrote", OUT, "entries:", len(entries), "courses:", len(courses))
