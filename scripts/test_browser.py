"""Optional actual-browser regression test for standalone preview (requires Playwright)."""
import argparse, io
from pathlib import Path
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def diff(a,b,region=None):
    a=Image.open(io.BytesIO(a)).convert("RGB")
    b=Image.open(io.BytesIO(b)).convert("RGB")
    if region:
        a,b=a.crop(region),b.crop(region)
    return ImageChops.difference(a,b).getbbox()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--chromium")
    parser.add_argument("--preview",type=Path,default=ROOT.parent/"Dominik_GitHub_Preview.html")
    parser.add_argument("--screenshots",type=Path)
    args=parser.parse_args()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=args.chromium,args=["--no-sandbox"])
        page=browser.new_page(viewport={"width":1000,"height":920},device_scale_factor=1)
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(args.preview.resolve().as_uri())
        def loaded(width):
            page.wait_for_function(f"Array.from(document.images).every(i=>i.complete && i.naturalWidth==={width})")
        def shot(name):
            if args.screenshots: page.screenshot(path=str(args.screenshots/name),full_page=True)
        loaded(840);page.wait_for_timeout(1400);shot("dk-desktop-dark.png")
        imgs=page.locator("main img.profile-art")
        def check_new_motion(theme,mobile):
            shots=[[],[]]
            for frame in range(3):
                for i,idx in enumerate((3,4)):
                    buf=imgs.nth(idx).screenshot()
                    shots[i].append(buf)
                    if args.screenshots:
                        (args.screenshots/f"{theme}-{'mobile' if mobile else 'desktop'}-card{idx}-frame{frame}.png").write_bytes(buf)
                if frame<2:page.wait_for_timeout(1750)
            assert any(diff(*p) for p in zip(shots[0],shots[0][1:])), "Technology ecosystem motion absent"
            w=Image.open(io.BytesIO(shots[1][0])).width
            for i in range(3):
                bounds=(17,76+i*160,203,76+(i+1)*160) if mobile else [(35,80,400,280),(423,73,605,218),(423,226,605,378)][i]
                region=tuple(int(c*w/(420 if mobile else 840)) for c in bounds)
                assert any(diff(a,b,region) for a,b in zip(shots[1],shots[1][1:])), f"Interest {i} motion absent at {theme} {'mobile' if mobile else 'desktop'}"
            print(f"PASS: four new visualizations moving at {theme}, {'mobile' if mobile else 'desktop'}.",flush=True)
        for idx in range(6):
            a=imgs.nth(idx).screenshot();page.wait_for_timeout(650);b=imgs.nth(idx).screenshot()
            assert bool(diff(a,b)) == (idx in (0,2,3,4)), f"Unexpected motion state in card {idx}"
        check_new_motion("dark",False)
        page.get_by_role("button",name="Light").click()
        loaded(840);page.wait_for_function("Array.from(document.images).every(i=>i.src===i.dataset.light)")
        page.wait_for_timeout(1300);shot("dk-desktop-light.png")
        check_new_motion("light",False)
        page.set_viewport_size({"width":390,"height":844});loaded(420)
        assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
        page.wait_for_timeout(1300);shot("dk-mobile-light.png")
        check_new_motion("light",True)
        engine=page.locator(".hero-engine")
        a=engine.screenshot();page.wait_for_timeout(650);b=engine.screenshot()
        assert diff(a,b),"Mobile hero engine motion absent"
        page.get_by_role("button",name="Dark").click();loaded(420)
        page.wait_for_function("Array.from(document.images).every(i=>i.src===i.getAttribute('data-dark-mobile'))")
        page.wait_for_timeout(1300);shot("dk-mobile-dark.png")
        check_new_motion("dark",True)
        page.get_by_role("button",name="Pause motion").click()
        page.wait_for_function("Array.from(document.images).every(i=>i.complete && i.src===i.getAttribute('data-dark-mobile-static'))")
        for idx in range(6):
            a=imgs.nth(idx).screenshot();page.wait_for_timeout(650);b=imgs.nth(idx).screenshot()
            assert not diff(a,b),f"Static card {idx} still moving"
        a=engine.screenshot();page.wait_for_timeout(650);b=engine.screenshot()
        assert not diff(a,b),"Mobile engine still moving in paused mode"
        reduced=browser.new_page(reduced_motion="reduce")
        reduced.goto(args.preview.resolve().as_uri())
        reduced.wait_for_function("Array.from(document.images).every(i=>i.complete && i.src===i.getAttribute('data-dark-static'))")
        assert reduced.get_by_role("button",name="Resume motion").count()==1
        assert not errors,errors
        browser.close()
        print("PASS: four animated SVGs in image mode, stable heatmap and timeline, theme switch, mobile layouts, pause and reduced-motion startup, no page errors.")
if __name__=="__main__":main()
