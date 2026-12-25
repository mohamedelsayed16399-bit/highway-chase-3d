import sys, json
from playwright.sync_api import sync_playwright
# usage: shoot.py <url> <prefix>  -> <prefix>-menu.png, <prefix>-game.png, <prefix>-garage.png
url, prefix = sys.argv[1], sys.argv[2]
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"])
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True,
                    user_agent="Mozilla/5.0 (Linux; Android 14; SM-A165F) AppleWebKit/537.36 Chrome/126 Mobile Safari/537.36")
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("response", lambda r: errs.append(f"http{r.status}: {r.url}") if r.status >= 400 else None)
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    pg.on("requestfailed", lambda r: errs.append(f"reqfail: {r.url}"))
    pg.goto(url, wait_until="commit", timeout=60000)
    pg.wait_for_timeout(3500)
    pg.screenshot(path=f"{prefix}-menu.png", timeout=90000)
    print("go text:", pg.evaluate("document.getElementById('go').textContent"))
    try:
        pg.wait_for_function("!document.getElementById('go').disabled", timeout=20000)
    except Exception as e:
        errs.append(f"go never enabled: {e}")
        print("ERRORS:", json.dumps(errs, ensure_ascii=False)); b.close(); sys.exit(0)
    # garage shot
    pg.evaluate("document.getElementById('garBtn').click()")
    pg.wait_for_timeout(1200)
    pg.screenshot(path=f"{prefix}-garage.png", timeout=90000)
    pg.evaluate("document.getElementById('garBack').click()")
    pg.evaluate("window.__noAdapt=true;G.q(0)")
    pg.evaluate("G.start()")
    pg.wait_for_timeout(600)
    # stage traffic close ahead for a readable game shot, god mode, then let it render
    pg.evaluate("""() => { G.god(); G.s.hp=G.s.mhp=9999;
      G.spawnAt('taxi',-3.4,-16); G.spawnAt('police',3.4,-24); G.spawnAt('truck',0,-40);
      G.spawnAt('sedan',-3.4,-34); G.spawnAt('amb',3.4,-52); G.step(30,.05); }""")
    pg.wait_for_timeout(1800)
    pg.screenshot(path=f"{prefix}-game.png", timeout=90000)
    # nitro + fire shot
    pg.evaluate("G.nitro(); G.fire()")
    pg.wait_for_timeout(350)
    pg.screenshot(path=f"{prefix}-nitro.png", timeout=90000)
    print("info:", pg.evaluate("G.info()"))
    b.close()
print("ERRORS:", json.dumps(errs, ensure_ascii=False))
