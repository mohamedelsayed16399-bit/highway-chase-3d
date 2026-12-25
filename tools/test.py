import sys, json
from playwright.sync_api import sync_playwright
url=sys.argv[1]; errs=[]; out={}; external=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
        args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"])
    ctx=b.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    pg=ctx.new_page()
    def route(r):
        if "127.0.0.1" in r.request.url or r.request.url.startswith("data:") or r.request.url.startswith("blob:"):
            r.continue_()
        else:
            external.append(r.request.url); r.abort()
    pg.route("**/*",route)
    pg.on("console",lambda m:errs.append(f"{m.type}: {m.text}") if m.type=="error" else None)
    pg.on("pageerror",lambda e:errs.append(f"pageerror: {e}"))
    pg.on("response",lambda r:errs.append(f"http{r.status}: {r.url}") if r.status>=400 else None)
    pg.goto(url,wait_until="commit",timeout=60000)
    pg.wait_for_function("window.G && !document.getElementById('go').disabled",timeout=60000)
    out['boot']=pg.evaluate("document.getElementById('go').textContent")
    pg.evaluate("localStorage.clear()")
    pg.reload(wait_until="commit")
    pg.wait_for_function("window.G && !document.getElementById('go').disabled",timeout=60000)
    pg.evaluate("window.__noAdapt=true;G.q(1);G.start()")
    out['drive']=pg.evaluate("()=>{G.god();G.step(400,.05);return JSON.parse(G.info())}")
    # fire at a staged sedan until wrecked
    out['shoot']=pg.evaluate("""()=>{const before=G.SV.rec.wrecks;G.setx(0);G.s.x=0;G.spawnAt('sedan',0,-14);
      for(let i=0;i<60;i++){G.s.fireCd=0;G.fire();G.step(3,.05)}
      return {wrecks:G.SV.rec.wrecks-before,info:JSON.parse(G.info())}}""")
    # nitro smash
    out['nitro']=pg.evaluate("""()=>{G.s.nitCd=0;G.nitro();G.spawnAt('taxi',0,-6);G.step(30,.05);
      return JSON.parse(G.info())}""")
    # all traffic types spawn + drive past
    out['types']=pg.evaluate("""()=>{['sedan','taxi','suv','sports','van','police','truck','amb']
      .forEach((k,i)=>G.spawnAt(k,[-3.4,0,3.4][i%3],-30-i*18));G.step(200,.05);return JSON.parse(G.info())}""")
    # crash damage (god off, no inv)
    out['crash']=pg.evaluate("""()=>{G.s.god=false;G.s.inv=0;G.s.nit=0;const hp=G.s.hp;
      G.spawnAt('truck',G.s.x,-3);G.step(4,.05);return {hpBefore:hp,hpAfter:G.s.hp,state:G.s.state}}""")
    # pause / resume
    out['pause']=pg.evaluate("()=>{G.pauseGame();const a=G.s.state;G.resumeGame();return{a,b:G.s.state}}")
    # level up by distance
    out['level']=pg.evaluate("()=>{G.god();G.s.dist=1500;G.step(10,.05);return G.s.lv}")
    # game over + save
    out['over']=pg.evaluate("""()=>{G.s.god=false;G.s.inv=0;G.s.hp=10;G.spawnAt('truck',G.s.x,-3);
      G.step(4,.05);return {state:G.s.state,save:JSON.parse(localStorage.getItem('hw_save_v1'))}}""")
    # garage buy with gold, select, persistence across reload
    pg.evaluate("G.toMenu()")
    out['garage']=pg.evaluate("""()=>{G.SV.gold=2000;document.getElementById('garBtn').click();
      const cards=[...document.querySelectorAll('.ccard')];
      cards[1].click(); /* sports 400 */
      const afterBuy={gold:G.SV.gold,car:G.SV.car,owned:G.SV.owned};
      document.getElementById('garBack').click();return afterBuy}""")
    pg.reload(wait_until="commit")
    pg.wait_for_function("window.G && !document.getElementById('go').disabled",timeout=60000)
    out['persist']=pg.evaluate("({gold:G.SV.gold,car:G.SV.car,owned:G.SV.owned,rec:G.SV.rec})")
    out['quality']=pg.evaluate("()=>[G.q(0),G.q(3),G.q(1)]")
    out['debug']=pg.evaluate("G.debug()")
    b.close()
out['external_requests']=external
print(json.dumps(out,ensure_ascii=False,indent=1))
print("ERRORS:",json.dumps(errs,ensure_ascii=False))
assert not errs, errs
assert not external, external
assert out['boot']=='انطلق' and out['drive']['d']>200 and out['shoot']['wrecks']>=1
assert out['crash']['hpAfter']<out['crash']['hpBefore']
assert out['pause']=={'a':'pause','b':'play'} and out['level']>=3
assert out['over']['state']=='over' and out['over']['save']['rec']['runs']>=1
assert out['garage']['car']=='sports' and out['persist']['car']=='sports'
print("TEST PASS")
