"""Rebuild the CSV and the standalone report using only Python and SQLite."""
import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLUMNS = "year dc other total q1 q2 q3 q4".split()


def read(path):
    with path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise ValueError("Unexpected column names or order")
        data = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("Missing or extra fields")
            data.append({k: int(row[k]) for k in COLUMNS})
    validate(data)
    return sorted(data, key=lambda row: row["year"])


def validate(data):
    if sorted(row["year"] for row in data) != list(range(2015, 2026)):
        raise ValueError("Expected one observation per year from 2015 to 2025")
    for row in data:
        if min(row.values()) <= 0:
            raise ValueError("Expected positive GWh")
        quarters = sum(row[f"q{i}"] for i in range(1, 5))
        if abs(quarters - row["dc"]) > 1 or abs(row["dc"] + row["other"] - row["total"]) > 1:
            raise ValueError(f"Totals do not reconcile in {row['year']}")


def analyse(data):
    validate(data)
    db = sqlite3.connect(":memory:")
    try:
        db.row_factory = sqlite3.Row
        db.execute("CREATE TABLE energy(year INTEGER PRIMARY KEY,dc,other,total,q1,q2,q3,q4)")
        db.executemany("INSERT INTO energy VALUES(:year,:dc,:other,:total,:q1,:q2,:q3,:q4)", data)
        return [dict(row) for row in db.execute((HERE / "trends.sql").read_text())]
    finally:
        db.close()


def report(rows):
    first, last = rows[0], rows[-1]
    growth = last['dc'] - first['dc']
    overall = last['total'] - first['total']
    peak = max(rows[1:], key=lambda r: r['dc_change'])
    bars, labels = [], []
    for i, row in enumerate(rows):
        x = 32 + 74*i
        h = row['dc'] / 8000 * 204
        y = 240 - h
        colour = '#e6a043' if row == last else '#168278'
        bars.append(f'<rect x="{x}" y="{y}" width="42" height="{h}" rx="4" fill="{colour}"/>')
        labels.append(f'<text x="{x+21}" y="{y-9}">{row["dc"]:,}</text>'
                      f'<text x="{x+21}" y="263" fill="#56666c">{row["year"]}</text>')
    chart = '<svg viewBox="0 0 844 280" role="img" aria-label="Annual electricity use in GWh">' + ''.join(bars+labels) + '</svg>'
    table = ''
    for r in rows:
        yoy = '—' if r['yoy_pct'] is None else f"{r['yoy_pct']:.1f}%"
        table += (f"<tr><td>{r['year']}</td><td>{r['dc']:,}</td><td>{r['other']:,}</td>"
                  f"<td>{r['total']:,}</td><td>{r['share_pct']:.1f}%</td><td>{yoy}</td>"
                  f"<td>{r['quarter_gap']:+d}</td><td>{r['component_gap']:+d}</td></tr>")
    values = dict(growth=f"{growth:,}", overall=f"{overall:,}", portion=f"{growth/overall:.1%}",
                  start=f"{first['share_pct']:.1f}%", end=f"{last['share_pct']:.1f}%",
                  peak=str(peak['year']), delta=f"{peak['dc_change']:,}", chart=chart, table=table)
    html = (HERE / 'template.html').read_text(encoding='utf-8')
    for key, val in values.items():
        html = html.replace('@'+key+'@', val)
    return html


if __name__ == "__main__":
    rows = analyse(read(HERE / "ireland.csv"))
    with (HERE / 'trends.csv').open('w', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    (HERE / 'report.html').write_text(report(rows), encoding='utf-8')
    print('Rebuilt report.html and trends.csv')
    html = report(rows)
    chart = html[html.index("<svg"):html.index("<"+"/svg>")+6]
    chart = chart.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" width="844" height="280" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#193840" ')
    chart = chart.replace('GWh">', 'GWh"><rect width="844" height="280" fill="#ffffff"/>')
    (HERE / 'trend.svg').write_text(chart, encoding='utf-8')
