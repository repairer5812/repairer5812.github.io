"""Use an isolated agent-browser session to measure and capture both marketing pages."""
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import quote

BASE = os.environ.get("PORTFOLIO_PREVIEW", "http://127.0.0.1:18947")
CAPTURES = Path(os.environ.get("PORTFOLIO_CAPTURES", "/tmp/portfolio-consolidation-captures"))
CAPTURES.mkdir(parents=True, exist_ok=True)
# PORTFOLIO_PAGES 로 나누면 여러 프로세스가 서로 다른 세션에서 동시에 검사할 수 있다.
# 예: PORTFOLIO_PAGES=home / about / training / rest
PAGES = {"home": "", "about": "about/", "training": "training/"}
SELECTED = os.environ.get("PORTFOLIO_PAGES", "home,about,training,rest").split(",")
SESSION = "portfolio-qa-" + "-".join(SELECTED)
JS = r"""(() => {
 const canvas=document.createElement('canvas'), ctx=canvas.getContext('2d');
 function rgba(color){ctx.clearRect(0,0,1,1);ctx.fillStyle=color;ctx.fillRect(0,0,1,1);return [...ctx.getImageData(0,0,1,1).data]}
 canvas.width=canvas.height=1;
 function lum(rgb){return rgb.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0)}
 function bg(el){for(let e=el;e;e=e.parentElement){const c=rgba(getComputedStyle(e).backgroundColor);if(c[3]>240)return c;}return [255,255,255,255]}
 const visible=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility==='visible'};
 const texts=[...document.querySelectorAll('header a,main h1,main h2,main h3,main h4,main p,main li,main a,main summary,main figcaption,main figcaption span,main dt,main dd,main .profile-reading span,footer a,footer p,footer li,footer h4')].filter(visible);
 const measured=texts.map(e=>{const a=lum(rgba(getComputedStyle(e).color)),b=lum(bg(e));return {ratio:(Math.max(a,b)+.05)/(Math.min(a,b)+.05),text:e.innerText.slice(0,35)}});
 const contrast=measured.filter(x=>x.ratio<4.5);
 const photo=document.querySelector('img[src="/images/portrait.jpg"]');
 const cta=[...document.querySelectorAll('main a')].find(e=>e.href.includes('forms/d/e/'));
 const inFirst=e=>{if(!e)return false;const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight&&r.width>0};
 const off=[...document.querySelectorAll('header *,main *,footer *')].filter(e=>visible(e)&&e.getBoundingClientRect().right>innerWidth+1).map(e=>e.tagName+'.'+e.className).slice(0,8);
 return {width:innerWidth,scroll:document.documentElement.scrollWidth,off,contrast,minContrast:Math.min(...measured.map(x=>x.ratio)),photo:inFirst(photo)&&photo.naturalWidth===1000,cta:inFirst(cta)};
})()"""
def browser(*args):
    output = subprocess.check_output(["agent-browser","--session",SESSION,*args], text=True)
    return "\n".join(line for line in output.splitlines() if not line.startswith("--- ")).strip()

failures = []
try:
    for page in [PAGES[key] for key in SELECTED if key in PAGES]:
        browser("open", BASE + "/" + page)
        browser("snapshot", "-i")
        for width, height in ((375,812),(390,844),(768,1024),(1440,900)):
            browser("set","viewport",str(width),str(height))
            browser("eval","Promise.all([document.fonts.ready,...[...document.images].map(i=>{i.loading='eager';return i.decode().catch(()=>null)})]).then(()=>true)")
            result=json.loads(browser("eval",JS))
            browser("eval","document.body.tabIndex=-1;document.body.focus({preventScroll:true})")
            browser("press","Tab")
            focus=json.loads(browser("eval","""(() => {
                const first=document.activeElement;
                const firstOutline=getComputedStyle(first).outlineStyle, firstWidth=getComputedStyle(first).outlineWidth;
                const outlined=e=>{const s=getComputedStyle(e);return s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0};
                const failed=[...document.querySelectorAll('a[href]')].filter(a=>a.getClientRects().length).filter(a=>{a.focus({preventScroll:true});return !outlined(a)}).map(a=>a.textContent.trim());
                return {outline:firstOutline,width:firstWidth,failed};
            })()"""))
            browser("eval","document.activeElement.blur();window.scrollTo(0,0)")
            name=(page.strip("/") or "home")+f"-{width}"
            browser("screenshot",str(CAPTURES/(name+".png")))
            browser("screenshot","--full",str(CAPTURES/(name+"-full.png")))
            print(name, result, focus, flush=True)
            if result["scroll"] != width or result["off"] or result["contrast"] or (page != "training/" and not result["photo"]) or not result["cta"] or focus["outline"] == "none" or focus["width"] == "0px" or focus["failed"]:
                failures.append(name)
    # Shared header and footer changed; verify legacy destinations at all widths.
    dist = Path(__file__).resolve().parents[1] / "dist"
    for path in sorted(dist.rglob("index.html")) if "rest" in SELECTED else []:
        route = "/" + str(path.relative_to(dist)).removesuffix("index.html")
        if route in ("/", "/about/", "/training/") or route.startswith("/수업/"):
            continue
        browser("open", BASE + quote(route))
        for width,height in ((375,812),(390,844),(768,1024),(1440,900)):
            browser("set","viewport",str(width),str(height))
            browser("eval","document.fonts.ready.then(()=>true)")
            result=json.loads(browser("eval","({width:innerWidth,scroll:document.documentElement.scrollWidth})"))
            print(route,width,result,flush=True)
            if result["width"] != result["scroll"]:
                failures.append(f"{route} {width}")
finally:
    browser("close")
print("Viewport failures:", failures)
sys.exit(bool(failures))
