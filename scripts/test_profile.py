"""Validate SVG image-mode safety, data integrity, generated asset names and README."""
import datetime as dt, json, re, unittest, xml.etree.ElementTree as ET
from pathlib import Path
from fetch_activity import parse
ROOT=Path(__file__).resolve().parents[1]
NS="{http://www.w3.org/2000/svg}"
class ProfileTest(unittest.TestCase):
    def test_calendar(self):
        data=json.loads((ROOT/"data/activity.json").read_text())
        days=data["days"]
        self.assertEqual(len(days),365)
        self.assertEqual(data["through"],days[-1]["date"])
        self.assertEqual(data["username"],"dominikkrystul")
        for a,b in zip(days,days[1:]):
            self.assertEqual((dt.date.fromisoformat(b["date"])-dt.date.fromisoformat(a["date"])).days,1)
        for day in days:
            self.assertIsInstance(day["count"],int)
            self.assertGreaterEqual(day["count"],0)
            self.assertIn(day["level"],range(5))
            self.assertEqual(day["level"]==0,day["count"]==0)
    def test_fail_closed(self):
        with self.assertRaises(ValueError): parse("<html>empty</html>")
    def test_assets(self):
        assets=list((ROOT/"assets").glob("*.svg"))
        self.assertEqual(len(assets),53)
        for f in assets:
            root=ET.parse(f).getroot()
            self.assertEqual(root.tag,NS+"svg")
            if f.stem=="engine-desktop-placeholder":
                self.assertEqual(root.attrib["height"],"1")
                continue
            self.assertEqual(root.attrib["width"],"420" if "-mobile" in f.stem else "840")
            self.assertIsNotNone(root.find(NS+"title"))
            self.assertIsNotNone(root.find(NS+"desc"))
            self.assertIn("prefers-reduced-motion",f.read_text())
            self.assertIn("font-family:'Instrument Serif'",f.read_text())
            self.assertIn("font-family:'Geist'",f.read_text())
            for node in root.iter(NS+"text"):
                self.assertNotIn("/", "".join(node.itertext()))
            self.assertIn("data:font/woff;base64,",f.read_text())
            if "-static" in f.stem:
                self.assertNotRegex(f.read_text(),r"animation\s*:")
                self.assertIsNone(root.find(".//"+NS+"animateMotion"))
                self.assertNotIn("@keyframes",f.read_text())
            self.assertLess(f.stat().st_size,500*1024)
            for el in root.iter():
                self.assertNotIn(el.tag,[NS+"script",NS+"foreignObject"])
                if el.tag==NS+"image":
                    self.assertTrue(f.stem.startswith("journey-"))
                    self.assertTrue(el.get("href","").startswith("data:image/png;base64,"))
                    import base64
                    self.assertTrue(base64.b64decode(el.get("href").split(",",1)[1],validate=True).startswith(b"\x89PNG\r\n\x1a\n"))
                for key,val in el.attrib.items():
                    self.assertFalse(key.lower().startswith("on"))
                    self.assertNotIn("http",val)
    def test_journey_and_hero(self):
        for f in (ROOT/"assets").glob("hero-*.svg"):
            r=ET.parse(f).getroot()
            text=" ".join("".join(n.itertext()) for n in r.iter(NS+"text"))
            self.assertIn("Incoming AI & Automation Intern",text)
            self.assertIn("Shades by Eric Kuster",text)
            self.assertNotIn("AI & automation engine",text)
            self.assertNotIn(" Input ", " "+text+" ")
            self.assertNotIn(" Actions ", " "+text+" ")
            if "-mobile" not in f.stem:
                self.assertIn("rotating neural network",f.read_text())
                if "-static" not in f.stem:
                    self.assertTrue("enginePacket" in f.read_text())
        for f in (ROOT/"assets").glob("engine-*-mobile*.svg"):
            self.assertIn("rotating neural network",f.read_text())
            if "-static" not in f.stem: self.assertIn("enginePacket",f.read_text())
        for f in (ROOT/"assets").glob("journey-*.svg"):
            r=ET.parse(f).getroot()
            text=" ".join("".join(n.itertext()) for n in r.iter(NS+"text"))
            self.assertIn("Education & experience",text)
            self.assertIn("AI & Automation Intern",text)
            self.assertIn("Starts Feb 2027",text)
            self.assertIn("Shades by Eric Kuster",text)
            self.assertIn("Sep 2026 to Feb 2027",text)
            self.assertIn("Rotkreuz, Switzerland",text)
    def test_new_sections(self):
        names={"Python","Java","TypeScript","JavaScript","Solidity","React","Vue.js","Node.js","Git"}
        for f in (ROOT/"assets").glob("technologies-*.svg"):
            r=ET.parse(f).getroot()
            self.assertTrue(names <= {"".join(n.itertext()) for n in r.iter(NS+"text")})
            self.assertEqual(len([n for n in r.iter() if "data-technology" in n.attrib]),9)
            if "-static" not in f.stem:
                self.assertIn("techNode",f.read_text())
                self.assertEqual(len(list(r.iter(NS+"animateMotion"))),3)
        for f in (ROOT/"assets").glob("interests-*.svg"):
            r=ET.parse(f).getroot()
            visible=" ".join("".join(n.itertext()) for n in r.iter(NS+"text"))
            for name in ("Artificial Intelligence","Process Automation","Software Engineering"):
                self.assertIn(name,visible)
            if "-static" not in f.stem:
                for motion in ("tfAttention","autoTrack","archTop"):
                    self.assertIn(motion,f.read_text())
                self.assertEqual(len(list(r.iter(NS+"animateMotion"))),4)
        self.assertFalse(list((ROOT/"assets").glob("portfolio-*.svg")))
        self.assertFalse(list((ROOT/"assets").glob("automation-*.svg")))
    def test_heatmap_cells_and_escrow(self):
        data=json.loads((ROOT/"data/activity.json").read_text())
        for f in (ROOT/"assets").glob("activity-*.svg"):
            r=ET.parse(f).getroot()
            cells=[n for n in r.iter(NS+"rect") if "data-level" in n.attrib]
            expected=[(day["level"],f'{day["date"]}: {day["count"]} contributions') for day in data["days"]]
            self.assertEqual([(int(n.get("data-level")),n.find(NS+"title").text) for n in cells],expected)
            self.assertNotIn("@keyframes",f.read_text())
        for f in (ROOT/"assets").glob("accord-*.svg"):
            r=ET.parse(f).getroot()
            labels={"".join(n.itertext()) for n in r.iter(NS+"text")}
            self.assertTrue({"Create","Accept","Fund","Submit","Approve","Withdraw","Locked","Claimable"} <= labels)
            self.assertEqual(len(list(r.iter(NS+"animateMotion"))),0 if "-static" in f.stem else 6)
            self.assertIn("Approval credits the provider. Withdrawal transfers funds.",labels)
    def test_readme(self):
        readme=(ROOT/"README.md").read_text()
        for path in re.findall(r'(?:srcset|src)="(assets/[^"]+)"',readme):
            self.assertTrue((ROOT/path).exists(),path)
        self.assertEqual(readme.count("<picture>"),7)
        self.assertNotIn("<script",readme)
        self.assertIn("[Personal portfolio](https://dominikkrystul.com/)",readme)
        self.assertIn("[LinkedIn](https://www.linkedin.com/in/dominik-krystul-605075276)",readme)
        self.assertLess(readme.index("[Personal portfolio]"),readme.index("activity-dark"))
if __name__=="__main__":unittest.main()
