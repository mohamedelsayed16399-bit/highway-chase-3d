import sys
from playwright.sync_api import sync_playwright
url=sys.argv[1]; kinds=['me','sports','taxi','police','suv','van','amb','truck']
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
        args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(url,wait_until="commit",timeout=60000)
    pg.wait_for_function("window.G && !document.getElementById('go').disabled",timeout=60000)
    pg.evaluate("window.__noAdapt=true;window.__freezeAngle=true;G.q(0)")
    for k in kinds:
        pg.evaluate(f"G.showcase('{k}');G.angle(2.25)")
        pg.wait_for_timeout(700)
        pg.screenshot(path=f"screenshots/car-{k}.png",timeout=90000)
    b.close()
print("ERRORS:",errs)
