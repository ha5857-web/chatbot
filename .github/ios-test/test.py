"""Real iOS Safari (simulator) scroll test driven by Appium/XCUITest.
Swipes are synthesized by XCTest as real touches, so iOS scroll handling
(UIScrollView, overflow scrolling, iframes) behaves as on a phone."""
import json, os, sys, time, traceback, urllib.parse
from appium import webdriver
from appium.options.ios import XCUITestOptions
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.common.actions import interaction

OUT = "out"; os.makedirs(OUT, exist_ok=True)
LOCAL = "http://localhost:8000"
REMOTE = "http://localhost:8001"
results = []

o = XCUITestOptions()
o.platform_name = "iOS"
o.automation_name = "XCUITest"
o.browser_name = "Safari"
o.device_name = os.environ["DEV"]
o.platform_version = os.environ["VER"]
o.udid = os.environ["UDID"]
for k, v in {"wdaLaunchTimeout": 600000, "wdaConnectionTimeout": 600000,
             "newCommandTimeout": 1200, "safariAllowPopups": True,
             "showXcodeLog": False, "webviewConnectTimeout": 30000}.items():
    o.set_capability("appium:" + k, v)
d = None
for i in range(3):
    try:
        d = webdriver.Remote("http://127.0.0.1:4723", options=o); break
    except Exception as e:
        print("session start failed", i, e); time.sleep(20)
if d is None:
    sys.exit(1)

WEB = None
WANT = ""
def web():
    global WEB
    ctxs = [c for c in d.contexts if c != "NATIVE_APP"]
    if WEB not in ctxs or WANT:
        try:
            info = d.execute_script("mobile: getContexts")
            print("contexts:", [(c.get("id"), (c.get("url") or "")[-40:]) for c in info])
            cands = [c for c in info if c.get("id") != "NATIVE_APP" and WANT and WANT in (c.get("url") or "")]
            if cands: WEB = cands[-1]["id"]
        except Exception as e:
            print("getContexts fail", e)
        if WEB not in ctxs: WEB = ctxs[-1]
    if d.current_context != WEB:
        d.switch_to.context(WEB)
def native():
    if d.current_context != "NATIVE_APP":
        d.switch_to.context("NATIVE_APP")

MEASURE = r"""
var r={}, n=0;
function lab(e,i){return (e.id?'#'+e.id:(e.className&&typeof e.className==='string'?'.'+e.className.trim().split(/\s+/)[0]:e.tagName))+':'+i}
function walk(doc,p){
  try{
    var se=doc.scrollingElement; r[p+' doc']=se?Math.round(se.scrollTop):0;
    var all=doc.querySelectorAll('*');
    for(var i=0;i<all.length;i++){var e=all[i];
      if(e.scrollHeight>e.clientHeight+4){var cs=getComputedStyle(e);
        if(/(auto|scroll)/.test(cs.overflowY)) r[p+' '+lab(e,i)]=Math.round(e.scrollTop);}}
    var fs=doc.querySelectorAll('iframe');
    for(var j=0;j<fs.length;j++){var f=fs[j];
      try{ if(f.contentDocument && f.contentDocument.documentElement) walk(f.contentDocument,p+'/'+(f.id||'if'+j)); }catch(e){ r[p+'/'+(f.id||'if'+j)+' xorigin']=-1; }}
  }catch(e){ r[p+' err']=String(e); }
}
walk(document,'top');
var info={lock:document.body.style.overflow+'|'+document.documentElement.style.overflow,
  tour:!!document.querySelector('.jt-ov'), h:innerHeight};
var c=document.elementFromPoint(innerWidth/2, innerHeight/2), chain=[];
while(c&&chain.length<5){chain.push(c.tagName+(c.id?'#'+c.id:'')+(c.className&&typeof c.className==='string'?'.'+c.className.trim().split(/\s+/).slice(0,2).join('.'):''));c=c.parentElement;}
info.atCenter=chain.join(' < ');
return JSON.stringify({pos:r, info:info});
"""

def measure():
    web()
    try:
        return json.loads(d.execute_script(MEASURE))
    except Exception as e:
        return {"pos": {}, "info": {"err": str(e)[:200]}}

def js(code):
    web()
    try:
        return d.execute_script("try{" + code + "}catch(e){return 'ERR '+e}")
    except Exception as e:
        return "EXC " + str(e)[:200]

def shot(name):
    native()
    try: d.get_screenshot_as_file(os.path.join(OUT, name + ".png"))
    except Exception as e: print("shot fail", name, e)

def dismiss_popups():
    native()
    from appium.webdriver.common.appiumby import AppiumBy
    n = 0
    for name in ["Close", "닫기", "Not Now", "Continue", "Dismiss", "OK"]:
        try:
            for el in d.find_elements(AppiumBy.ACCESSIBILITY_ID, name):
                if el.is_displayed(): el.click(); n += 1; time.sleep(0.6)
        except Exception: pass
    return n

SWIPE_MODE = "w3c"
def swipe(direction="up"):
    native()
    s = d.get_window_size(); w, h = s["width"], s["height"]
    if SWIPE_MODE == "mobile":
        d.execute_script("mobile: swipe", {"direction": direction}); return
    if SWIPE_MODE == "drag":
        y1, y2 = (h * 0.68, h * 0.32) if direction == "up" else (h * 0.32, h * 0.68)
        d.execute_script("mobile: dragFromToForDuration", {"duration": 0.5, "fromX": w/2, "fromY": y1, "toX": w/2, "toY": y2}); return
    s = d.get_window_size(); w, h = s["width"], s["height"]
    x = w * 0.5
    y1, y2 = (h * 0.68, h * 0.32) if direction == "up" else (h * 0.32, h * 0.68)
    f = PointerInput(interaction.POINTER_TOUCH, "finger")
    a = ActionBuilder(d, mouse=f, duration=350)
    a.pointer_action.move_to_location(int(x), int(y1))
    a.pointer_action.pointer_down()
    a.pointer_action.pause(0.05)
    a.pointer_action.move_to_location(int(x), int(y2))
    a.pointer_action.release()
    a.perform()

def step(name, note=""):
    try:
        b = measure(); shot(name + "_a")
        swipe("up"); time.sleep(1.5)
        a = measure(); shot(name + "_b")
        ch = {k: [b["pos"].get(k), v] for k, v in a["pos"].items() if b["pos"].get(k) != v}
        res = {"step": name, "note": note, "scrolled": bool(ch), "changed": ch,
               "scrollables": [k for k in a["pos"] if not k.endswith(" doc") or a["pos"][k]],
               "before": b["info"], "after": a["info"]}
    except Exception as e:
        res = {"step": name, "error": traceback.format_exc()[-600:]}
    results.append(res)
    print(json.dumps(res, ensure_ascii=False)[:700]); sys.stdout.flush()
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), ensure_ascii=False, indent=1)

def load(url, wait=7):
    global WANT
    web(); d.get(url); time.sleep(wait)
    WANT = url.split("?")[0]
    print("popups dismissed:", dismiss_popups()); time.sleep(0.5)
    web()

SKIP_TOURS = """
var n=0; function k(doc){ try{ doc.querySelectorAll('.jt-skip').forEach(function(b){b.click();n++});
 doc.querySelectorAll('iframe').forEach(function(f){ try{ k(f.contentDocument) }catch(e){} }); }catch(e){} }
k(document); return n;"""
CLOSE_OV = """
var b=document.querySelector('.chat-ov.on .chat-ov-x'); if(b){b.click();return 'closed'} return 'none';"""

try:
    # 0) calibrate the swipe on a plain long page
    load(LOCAL + "/.github/ios-test/control.html", 5)
    for mode in ["w3c", "mobile", "drag"]:
        SWIPE_MODE = mode
        js("window.scrollTo(0,0); return 1"); time.sleep(0.8)
        step("00_control_" + mode)
    ok = [r["step"][11:] for r in results if r.get("scrolled")]
    print("working swipe modes:", ok)
    SWIPE_MODE = ok[0] if ok else "w3c"
    # 1) first visit, exactly as a new visitor sees it
    load(LOCAL + "/app.html", 9)
    step("01_home_first_visit")
    print("skip tours:", js(SKIP_TOURS)); time.sleep(1)
    js("window.scrollTo(0,0); return 1"); time.sleep(0.5)
    step("02_home")
    for v in ["faq"]:
        js("go('%s'); return 1" % v); time.sleep(1.5)
        step("03_view_" + v)
    overlays = [("chat", "toChatbot()"), ("cal", "openCalendarOverlay()"),
                ("manual", "openManual()"), ("video", "openVideoGuideOverlay('')")]
    for nm, opener in overlays:
        load(LOCAL + "/app.html", 6)
        js("go('home'); window.scrollTo(0,0); return 1"); time.sleep(1)
        print(nm, "open:", js(opener + "; return 'ok'")); time.sleep(6)
        step("10_%s_inside_first" % nm)
        print("skip tours:", js(SKIP_TOURS)); time.sleep(1)
        step("11_%s_inside" % nm)
        print(nm, "close:", js(CLOSE_OV)); time.sleep(1.5)
        js("window.scrollTo(0,0); return 1"); time.sleep(0.5)
        print(nm, "still open:", js("return [].map.call(document.querySelectorAll('.chat-ov.on,.cal-gate.on'),function(e){return e.id}).join(',')||'none'"))
        step("12_%s_after_close" % nm)
    # calendar is a separate page: open it, scroll, go back with its back button, scroll home
    load(LOCAL + "/app.html", 6)
    js("openCalendarOverlay(); return 1"); time.sleep(7)
    WANT = LOCAL + "/calendar.html"; js(SKIP_TOURS); time.sleep(1)
    step("13_calendar_page")
    print("back:", js("history.back(); return 1")); time.sleep(6)
    WANT = LOCAL + "/app.html"
    js("window.scrollTo(0,0); return 1"); time.sleep(0.5)
    step("14_home_after_calendar_back")
    # e-book code gate (card overlay)
    js("openReaderGate(false); return 1"); time.sleep(2)
    step("15_reader_gate")
    # 2) remote patient page
    load(REMOTE + "/" + urllib.parse.quote("자라다케어_환아용.html"), 9)
    step("20_remote_first")
    js(SKIP_TOURS); time.sleep(1)
    step("21_remote")
    load(REMOTE + "/calendar.html", 8)
    js(SKIP_TOURS); time.sleep(1)
    step("22_remote_calendar")
    # 3) live site as deployed now
    load("https://jaradacare.com/app.html", 10)
    js(SKIP_TOURS); time.sleep(1)
    step("30_live_home")
except Exception:
    traceback.print_exc()
finally:
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), ensure_ascii=False, indent=1)
    try: d.quit()
    except Exception: pass
