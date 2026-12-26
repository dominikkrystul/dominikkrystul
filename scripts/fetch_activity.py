"""Read the public GitHub contribution calendar. Fail closed on markup changes."""
import argparse, datetime as dt, json, re, urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER = "dominikkrystul"
URL = f"https://github.com/users/{USER}/contributions"

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells, self.tips = {}, {}
        self.current = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a and "data-level" in a:
            self.cells[a["id"]] = (a["data-date"], int(a["data-level"]))
        if tag == "tool-tip" and a.get("for"):
            self.current = a["for"]
            self.tips[self.current] = ""
    def handle_data(self, data):
        if self.current is not None:
            self.tips[self.current] += data
    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.current = None

def parse(html):
    p = Calendar()
    p.feed(html)
    rows = []
    for key, (date, level) in p.cells.items():
        dt.date.fromisoformat(date)
        match = re.match(r"^(No|[\d,]+) contributions? on ", p.tips.get(key, "").strip())
        if not match or level not in range(5):
            raise ValueError(f"Unrecognized contribution cell: {date}")
        count = 0 if match[1] == "No" else int(match[1].replace(",", ""))
        if (count == 0) != (level == 0):
            raise ValueError(f"Inconsistent contribution cell: {date}")
        rows.append({"date": date, "count": count, "level": level})
    rows.sort(key=lambda r:r["date"])
    if not 365 <= len(rows) <= 373:
        raise ValueError(f"Unexpected calendar length: {len(rows)}")
    days = [dt.date.fromisoformat(r["date"]) for r in rows]
    if any((b-a).days != 1 for a,b in zip(days, days[1:])):
        raise ValueError("Calendar is not contiguous")
    today = dt.datetime.now(dt.timezone.utc).date()
    if abs((days[-1]-today).days) > 2:
        raise ValueError("Calendar is stale")
    return rows[-365:]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path, help="Use a locally downloaded public calendar")
    args = parser.parse_args()
    if args.html:
        html = args.html.read_text()
    else:
        request = urllib.request.Request(URL, headers={"User-Agent":"DK-Profile-Calendar/1.0", "Accept-Language":"en-US,en;q=0.9"})
        with urllib.request.urlopen(request, timeout=30) as response:
            html = response.read(2_000_000).decode("utf-8")
    rows = parse(html)
    out = ROOT/"data/activity.json"
    payload = {"source": URL, "username": USER, "through": rows[-1]["date"], "days": rows}
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2)+"\n")
    tmp.replace(out)
    print(f"{len(rows)} days, {sum(r['count'] for r in rows)} contributions through {rows[-1]['date']}")

if __name__ == "__main__":
    main()
