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

# RYA personal log layout: date, vessel, type and LOA, passage, days on
# board, distance, night hours, tidal, capacity. The CSV keeps every outing;
# the page groups routine day sails by boat, venue and year, and lists
# dinghy sailing separately, outside the yacht totals.
import re
from collections import OrderedDict


def fnum(x):
    try:
        return float(x)
    except ValueError:
        return 0.0


def sort_key(date):
    p = [int(x) for x in date.split("/")]
    return (p[-1], p[-2], p[0] if len(p) == 3 else 0)


def days_of(rs):
    """Days on board: distinct dates, or the 'N days' stated in the route."""
    total = 0
    for d in {r[0] for r in rs}:
        stated = [int(m.group(1)) for r in rs if r[0] == d
                  for m in [re.search(r"(\d+) days", r[3])] if m]
        total += max(stated) if stated else 1
    return total


def standalone(r):
    """Passages keep their own line: tidal waters or night hours."""
    return r[6].strip().lower() == "yes" or fnum(r[5]) > 0


VENUES = [("Parana", "Parana River (AR)"), ("Barcelona", "Barcelona coast (ES)"),
          ("Garda", "Lake Garda (IT)")]


entries = [(r + [""] * 9)[:9] for r in entries]
dinghy = [r for r in entries if "dinghy" in r[2].lower()]
yacht = [r for r in entries if "dinghy" not in r[2].lower()]

lines = []   # (sort key, date, vessel, type, passage, days, miles, night, tidal, capacity)
groups = OrderedDict()
for r in yacht:
    date, vessel, size, route, dist, night, tidal, role, _ = r
    size = size.replace(" (Monohull)", "")
    if standalone(r):
        lines.append((sort_key(date), date[-7:], vessel, size, route, days_of([r]),
                      num(dist) if dist else "", "" if fnum(night) == 0 else num(night), tidal, role))
    else:
        groups.setdefault(date[-4:], []).append(r)
for year, rs in groups.items():   # one line per year for day sails
    venues = [label for key, label in VENUES if any(key in r[3] for r in rs)]
    feet = [int(x) for r in rs for x in re.findall(r"\d+", r[2].split("/")[0])]
    loa = f"{min(feet)}ft" if min(feet) == max(feet) else f"{min(feet)} to {max(feet)}ft"
    roles = "Crew, Skipper" if any("Skipper" in r[7] for r in rs) else "Crew"
    lines.append((sort_key(rs[0][0]), year, "Various", f"{loa} / Keelboats and yachts",
                  f"{len(rs)} day sails and regattas: {', '.join(venues)}", days_of(rs),
                  num(str(sum(fnum(r[4]) for r in rs))), "", "No", roles))
lines.sort(key=lambda l: l[0])

entry_html = [f"""
      <tr>
        <td class="nw">{esc(d)}</td>
        <td>{esc(v)}</td>
        <td class="dim">{esc(t)}</td>
        <td>{esc(psg)}</td>
        <td class="n">{days}</td>
        <td class="n">{miles}</td>
        <td class="n">{night}</td>
        <td>{esc(tidal)}</td>
        <td>{esc(cap)}</td>
      </tr>""" for _, d, v, t, psg, days, miles, night, tidal, cap in lines]

T_MILES = num(str(sum(fnum(r[4]) for r in yacht)))
T_TIDAL = num(str(sum(fnum(r[4]) for r in yacht if r[6].strip().lower() == "yes")))
T_NIGHT = num(str(sum(fnum(r[5]) for r in yacht)))
T_DAYS = sum(l[5] for l in lines)

dinghy_text = ""
if dinghy:
    years = sorted({r[0][-4:] for r in dinghy})
    dinghy_text = (f"Dinghy sailing, not included above: {len(dinghy)} outings in {years[0]} to {years[-1]} "
                   f"on 12ft dinghies ({', '.join(sorted({r[1] for r in dinghy}))}), Parana River, Argentina, "
                   f"{num(str(sum(fnum(r[4]) for r in dinghy)))} NM as crew.")

course_html = "".join(
    f"""
      <tr><td class="nw">{esc(d)}</td><td>{esc(n)}</td><td class="dim">{esc(b)}</td></tr>"""
    for d, n, b, _ in ((r + [""] * 4)[:4] for r in courses)
)

totals = (f'{T_MILES} NM &middot; {T_TIDAL} NM tidal &middot; '
          f'{T_NIGHT} night hours &middot; {T_DAYS} days on board')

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
  .hero {{ display: block; width: 100%; height: auto; aspect-ratio: 5 / 2; object-fit: cover;
    object-position: 50% 35%; margin: 0 0 28px; }}
  .strip {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 40px 0 0; }}
  .strip img {{ display: block; width: 100%; aspect-ratio: 3 / 4; object-fit: cover; }}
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
    .strip {{ display: none; }}
  }}
</style>
</head>
<body>
  <img class="hero" src="photos/helm.jpg" alt="Ezequiel Garcia at the helm" width="1840" height="1035">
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
        <th class="n">Days</th><th class="n">Miles</th><th class="n">Night hrs</th><th>Tidal</th><th>Capacity</th>
      </tr>
    </thead>
    <tbody>{''.join(entry_html)}
    </tbody>
    <tfoot>
      <tr><td colspan="4">Total</td><td class="n">{T_DAYS}</td><td class="n">{T_MILES}</td><td class="n">{T_NIGHT}</td><td colspan="2"></td></tr>
    </tfoot>
  </table>
  </div>
  <p class="note">{esc(dinghy_text)}</p>
  <p class="note">{esc(notes_text)}</p>

  <div class="strip">
    <img src="photos/river.jpg" alt="Keelboat racing on the Parana River" loading="lazy">
    <img src="photos/dock.jpg" alt="Rigged dinghy at the dock" style="object-position: 50% 100%" loading="lazy">
    <img src="photos/chart.jpg" alt="At the chart table" style="object-position: 50% 35%" loading="lazy">
  </div>
</body>
</html>"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(doc)
print("wrote", OUT, "lines:", len(lines), "entries:", len(entries), "courses:", len(courses))
