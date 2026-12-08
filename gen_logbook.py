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


entry_html = []
for i, r in enumerate(entries, 1):
    date, vessel, size, route, dist, night, tidal, role, remarks = (r + [""] * 9)[:9]
    entry_html.append(f"""
      <tr>
        <td class="num">{i}</td>
        <td class="date">{esc(date)}</td>
        <td class="vessel">{esc(vessel)}</td>
        <td class="size">{esc(size)}</td>
        <td class="route">{esc(route)}</td>
        <td class="c">{esc(dist)}</td>
        <td class="c">{esc(night)}</td>
        <td class="c">{esc(tidal)}</td>
        <td class="role">{esc(role)}</td>
        <td class="remarks">{esc(remarks)}</td>
      </tr>""")

sum_lookup = {}
notes_text = ""
for r in summary:
    key = r[0].strip().lower()
    if key == "notes":
        notes_text = r[1] if len(r) > 1 else ""
    elif len(r) > 1:
        sum_lookup[key] = r[1].strip()

wanted = ["Total miles (NM)", "Tidal miles", "Night hours", "Days afloat", "Log entries"]
stat_html = "".join(
    f"""
      <div class="stat"><div class="val">{esc(sum_lookup.get(m.lower(), ""))}</div><div class="lbl">{esc(m)}</div></div>"""
    for m in wanted
)

course_html = []
for r in courses:
    date, name, body, remarks = (r + [""] * 4)[:4]
    course_html.append(f"""
      <tr>
        <td class="date">{esc(date)}</td>
        <td class="vessel">{esc(name)}</td>
        <td>{esc(body)}</td>
        <td class="remarks">{esc(remarks)}</td>
      </tr>""")

doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sailing Logbook - Ezequiel Garcia</title>
<style>
  @page {{ size: A4 landscape; margin: 14mm 12mm; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: "Helvetica Neue", Arial, sans-serif; color: #1a2733; font-size: 14px;
    margin: 0 auto; padding: 28px 20px 48px; max-width: 1280px; }}
  header.title {{ border-bottom: 3px solid #0b3d62; padding-bottom: 10px; margin-bottom: 18px; }}
  header.title h1 {{ margin: 0; font-size: 1.9em; color: #0b3d62; letter-spacing: .5px; }}
  header.title .sub {{ color: #4a6275; font-size: 1.05em; margin-top: 4px; }}
  h2 {{ font-size: 1.25em; color: #0b3d62; border-bottom: 2px solid #0b3d62;
    padding-bottom: 4px; margin: 28px 0 10px; }}
  .stats {{ display: flex; flex-wrap: wrap; gap: 10px; }}
  .stat {{ flex: 1 1 130px; border: 1px solid #d4dde4; border-top: 3px solid #0b3d62;
    background: #f3f7fa; padding: 10px 12px; }}
  .stat .val {{ font-size: 1.8em; font-weight: 700; color: #0b3d62; }}
  .stat .lbl {{ font-size: .8em; text-transform: uppercase; letter-spacing: .4px; color: #4a6275; }}
  .scroll {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; width: 100%; }}
  thead th {{
    background: #0b3d62; color: #fff; font-size: .85em; text-transform: uppercase;
    letter-spacing: .4px; padding: 7px 6px; text-align: left; border: 1px solid #0b3d62;
  }}
  tbody td {{ padding: 5px 6px; border: 1px solid #d4dde4; vertical-align: top; line-height: 1.35; }}
  tbody tr:nth-child(even) {{ background: #f3f7fa; }}
  td.num {{ text-align: right; color: #7a8c99; }}
  td.c {{ text-align: center; }}
  td.date {{ white-space: nowrap; }}
  td.vessel {{ font-weight: 600; }}
  td.role {{ font-weight: 600; color: #0b3d62; }}
  td.remarks {{ color: #3a4d5c; min-width: 220px; }}
  .notes {{ margin-top: 10px; color: #3a4d5c; }}
  .notes b {{ color: #0b3d62; }}
  section {{ page-break-inside: avoid; }}

  @media print {{
    body {{ font-size: 8.4px; padding: 0; max-width: none; }}
    .scroll {{ overflow: visible; }}
    td.remarks {{ min-width: 0; }}
    h2 {{ margin-top: 16px; }}
  }}
</style>
</head>
<body>
  <header class="title">
    <h1>Sailing Logbook &middot; Ezequiel Garcia</h1>
    <div class="sub">Sailing experience record &middot; {len(entries)} log entries &middot; {len(courses)} courses</div>
  </header>

  <section class="summary">
    <div class="stats">{stat_html}
    </div>
    <p class="notes"><b>Notes:</b> {esc(notes_text)}</p>
  </section>

  <section class="courses">
    <h2>Courses and certificates</h2>
    <div class="scroll">
    <table>
      <thead>
        <tr><th>Date</th><th>Course / Certificate</th><th>Awarding body</th><th>Remarks</th></tr>
      </thead>
      <tbody>{''.join(course_html)}
      </tbody>
    </table>
    </div>
  </section>

  <h2>Log entries</h2>
  <div class="scroll">
  <table>
    <thead>
      <tr>
        <th>#</th><th>Date</th><th>Vessel</th><th>Size / Type</th><th>Voyage / Route</th>
        <th>Dist (NM)</th><th>Night hrs</th><th>Tidal</th><th>Role</th><th>Remarks</th>
      </tr>
    </thead>
    <tbody>{''.join(entry_html)}
    </tbody>
  </table>
  </div>
</body>
</html>"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(doc)
print("wrote", OUT, "entries:", len(entries), "courses:", len(courses))
