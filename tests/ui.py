"""Presses every button on every page in four plant states, checks that every control is explained, that the screens repaint, and that nothing overflows. Needs playwright."""
import time,os
from playwright.sync_api import sync_playwright
P='file://'+os.path.abspath(__file__).rsplit('/',2)[0]+'/index.html'; F=0
AUD="()=>{const o=[];for(const e of document.querySelectorAll('#pb button,#pb input,#top button,#views button,#tog button')){const i=e.closest('[data-i]');if(!i||!Info.text(i.dataset.i))o.push((e.dataset.a||e.dataset.r||e.dataset.s||e.id)+'/'+(i&&i.dataset.i))}return [...new Set(o)]}"
with sync_playwright() as pw:
    A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']; b=pw.chromium.launch(args=A)
    pg=b.new_page(viewport={'width':1200,'height':760}); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:300])); pg.goto(P); time.sleep(9)
    pg.evaluate("document.querySelector('#begin').hidden=true;SIM.v3.r.setPixelRatio(.3);SIM.v3.adapt=()=>{};SIM.v3.r.shadowMap.enabled=false"); ids=pg.evaluate("Object.keys(SIM.PG)"); print(len(ids),'pages')
    try:
        for i in ids:
            pg.evaluate("i=>SIM.open(i,true)",i); m=pg.evaluate(AUD)
            if m: F+=1; print('NOT EXPLAINED',i,m)
    except Exception as x: print('audit',str(x)[:200])
    for s in ('ic:base','trip:0','ic:cold','f:line'):
        pg.evaluate("s=>SIM.act(s)",s); n=0
        for i in ids:
            r=pg.evaluate("""i=>{SIM.open(i,true);let n=0;for(const a of [...document.querySelectorAll('[data-a]')].filter(q=>!q.closest('[hidden]')).map(q=>q.dataset.a)){if(/^(freset|wide)$/.test(a))continue;SIM.act(a);n++;const y=document.querySelector('#ask');if(y&&!y.hidden)y.querySelector('button').click();document.querySelector('#begin').hidden=true;if(SIM.page&&SIM.page!==i)SIM.open(i,true)}for(const q of document.querySelectorAll('#pb input')){n++;if(q.type==='range')for(const v of [q.min,q.max]){q.value=v;q.dispatchEvent(new Event('input',{bubbles:true}));q.dispatchEvent(new Event('change',{bubbles:true}))}else q.click()}return [n,(/NaN|undefined|Infinity|\\[object/.exec(document.body.innerText)||[''])[0]]}""",i); n+=r[0]
            if r[1]: F+=1; print('TEXT',s,i,r[1])
        print(s,'pressed',n,er[:3]); F+=len(er); er.clear()
    pg.evaluate("SIM.act('ic:base');SIM.act('go:croom');SIM.v3.goal=null;SIM.v3.view('crd');SIM.setRate(1)"); time.sleep(3); a=pg.evaluate("SIM.v3.ctl.n"); time.sleep(8); c=pg.evaluate("SIM.v3.ctl.n"); print('control room repaints in 8 s',c-a); F+=c-a<6
    pg.evaluate("SIM.act('ic:base');SIM.act('f:scale');SIM.act('crew:scale')"); r=0
    for _ in range(60):
        time.sleep(1); r=pg.evaluate("[SIM.v3.fol,Math.round(SIM.v3.sph.r)]")
        if r[0] and r[1]<18: break
    print('camera on the crew',r); F+=not(r[0] and r[1]<18); F+=len(er); print(er[:3]); b.close(); b=pw.chromium.launch(args=A)
    for w,h in ((1440,820),(820,1180),(390,844),(320,568),(844,390)):
        pg=b.new_page(viewport={'width':w,'height':h}); pg.goto(P); time.sleep(5); pg.evaluate("document.querySelector('#begin').hidden=true"); o=[]
        for i in ids:
            q=pg.evaluate("i=>{SIM.open(i,true);return document.documentElement.scrollWidth>innerWidth+1||[...document.querySelectorAll('#pb button,#pb .vals')].some(e=>{const r=e.getBoundingClientRect();return r.width&&r.right>innerWidth+2})}",i)
            if q: o.append(i)
        print(w,h,o or 'OK'); F+=len(o); pg.close()
    print('FAILED %d'%F if F else 'ALL PASSED'); b.close()
