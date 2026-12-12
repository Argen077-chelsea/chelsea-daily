#!/usr/bin/env python3
"""สร้างการ์ด HTML คลิป 16:9 "เชลซี @ แมนซิตี้ 2026-12-12" จากเวลาในเสียงพากย์จริง (audio/vo.mp3)

เวลาทั้งหมดเขียนเป็น "วินาทีของไฟล์เสียง" (A) แล้วแปลงเป็นวินาทีของคลิป V = A + OFF
เวลาได้จากช่วงหยุด (ffmpeg silencedetect) + การถอดเสียง Whisper เทียบกับบท — เป็นค่าประมาณ ไม่ใช่รายคำ
"""
import json, sys
from pathlib import Path

OFF = 4.0                 # อินโทร (วินาที) ก่อนเสียงพากย์เริ่ม
VO_END = 99.72            # ไฟล์เสียงยาว 99.72 วิ
TAIL = 4.8                # ค้างภาพหลังเสียงจบ
FPS = 30

def fr(v):               # ปัดเป็นเฟรม
    return round(v * FPS) / FPS

TOTAL = fr(OFF + VO_END + TAIL)

# ---- ขอบเขตบีต (เวลาเสียง A) = กึ่งกลางช่วงหยุดระหว่างหัวข้อ ----
CUT = [0.0, 11.3, 23.25, 36.6, 47.8, 64.07, 77.64, 92.28, None]
KEYS = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"]
BEAT_V = [0.0]            # intro เริ่ม 0
V_STARTS = {"intro": 0.0}
for i, k in enumerate(KEYS):
    V_STARTS[k] = fr(CUT[i] + OFF) if i else fr(OFF)
V_STARTS["s1"] = fr(OFF)
ORDER = ["intro"] + KEYS
ENDS = {}
for i, k in enumerate(ORDER):
    ENDS[k] = V_STARTS[ORDER[i + 1]] if i + 1 < len(ORDER) else TOTAL
DUR = {k: round(ENDS[k] - V_STARTS[k], 4) for k in ORDER}

# ---- คำบรรยาย: (A เริ่ม, A จบ, ข้อความตามบท) ----
CAPS = {
 "s1": [(0.45,1.61,"ศึกใหญ่พรีเมียร์ลีก"),
        (2.40,3.95,"ศึกพรีเมียร์ลีกคืนนี้"),
        (3.95,7.58,"เชลซีบุกเยือนแมนเชสเตอร์ ซิตี้ ที่สนามเอติฮัด สเตเดียม"),
        (7.91,9.52,"แข่งขันเวลาเที่ยงคืนครึ่ง"),
        (9.81,10.79,"ตามเวลาประเทศไทย")],
 "s2": [(11.80,12.64,"ฟอร์มก่อนเกม"),
        (13.28,16.9,"เชลซีมีความมั่นใจ หลังถล่มลิเวอร์พูลสามประตูต่อศูนย์"),
        (16.9,18.42,"และชนะในลีกสองนัดติด"),
        (18.82,22.75,"ส่วนแมนซิตี้เพิ่งแพ้บาร์เซโลนา หนึ่งประตูต่อสองในเกมยุโรป")],
 "s3": [(23.745,24.88,"ความพร้อมเชลซี"),
        (25.62,26.77,"ข่าวความพร้อมของทีม"),
        (27.05,29.08,"เชลซีจะไม่มี ชูเอา เปโดร"),
        (29.36,31.36,"รีซ เจมส์ และจอร์เรล ฮาโต"),
        (31.64,32.60,"ที่ยังมีอาการบาดเจ็บ"),
        (33.12,36.15,"จึงต้องจัดทัพโดยพิจารณาความสมบูรณ์ของผู้เล่นที่เหลือ")],
 "s4": [(37.03,37.86,"ข่าวดีแนวรับ"),
        (38.50,40.28,"ข่าวดีคือ แม็กซ็องซ์ ลาครัวซ์"),
        (40.54,41.52,"กลับมาฝึกซ้อมแล้ว"),
        (41.79,44.43,"แต่ยังต้องติดตามว่าจะได้ออกสตาร์ตเป็นตัวจริงหรือไม่"),
        (44.95,47.29,"การกลับมาของเขาช่วยเพิ่มทางเลือกในแนวรับ")],
 "s5": [(48.32,49.61,"แผนที่น่าจับตา"),
        (50.20,50.86,"ในเชิงแท็กติก"),
        (51.40,52.19,"เชลซีอาจใช้ระบบ"),
        (52.44,54.69,"สี่สองสามหนึ่ง"),
        (54.97,56.24,"เน้นปิดพื้นที่ตรงกลาง"),
        (56.53,58.68,"ลดช่องว่างระหว่างแนวรับกับกองกลาง"),
        (58.98,60.44,"และใช้ความเร็วในการสวนกลับ"),
        (60.84,61.98,"ทั้งหมดเป็นการวิเคราะห์"),
        (62.23,63.56,"ไม่ใช่แผนที่ยืนยันแล้ว")],
 "s6": [(64.58,66.02,"จุดตัดสินเกม"),
        (67.11,69.07,"หัวใจสำคัญคือการคุมแดนกลาง"),
        (69.35,70.81,"ไม่เสียบอลในพื้นที่อันตราย"),
        (71.10,73.23,"และระวังการเข้าทำของเออร์ลิง ฮาลันด์"),
        (73.64,75.40,"หากเชลซีรักษาระเบียบเกมรับได้"),
        (75.72,77.11,"ก็มีโอกาสเก็บคะแนนกลับบ้าน")],
 "s7": [(78.17,79.70,"บทสรุปก่อนเกม"),
        (80.70,84.75,"แบบจำลองของออปตาให้แมนซิตี้มีโอกาสชนะห้าสิบหกจุดหกเปอร์เซ็นต์"),
        (85.14,86.72,"แต่เชลซียังมีลุ้นแบ่งแต้ม"),
        (87.09,89.36,"สกอร์ที่เราคาดการณ์คือหนึ่งประตูต่อหนึ่ง"),
        (89.69,91.74,"อย่าลืมติดตามรายชื่อจริงก่อนเริ่มเกม")],
 "s8": [(93.44,94.41,"พร้อมเชียร์สิงห์บลูส์"),
        (95.30,96.79,"คืนนี้มาร่วมลุ้นกันว่า"),
        (97.01,99.72,"เชลซีจะบุกไปเก็บคะแนนที่เอติฮัดได้หรือไม่")],
}

TITLES = {"s1":"ศึกใหญ่พรีเมียร์ลีก","s2":"ฟอร์มก่อนเกม","s3":"ความพร้อมเชลซี","s4":"ข่าวดีแนวรับ",
          "s5":"แผนที่น่าจับตา","s6":"จุดตัดสินเกม","s7":"บทสรุปก่อนเกม","s8":"พร้อมเชียร์สิงห์บลูส์"}
HEAD_T = {"s1":(0.27,1.9),"s2":(11.7,12.9),"s3":(23.7,25.1),"s4":(36.95,38.15),"s5":(48.25,49.9),
          "s6":(64.5,66.3),"s7":(78.1,79.95),"s8":(92.8,94.7)}   # (เริ่ม, ปิดหัวข้อ) เวลาเสียง

def A(k, a):
    """เวลาเสียง a → วินาทีในการ์ด k"""
    return round(a + OFF - V_STARTS[k], 3)

CSS = r"""
@font-face{font-family:Prompt;font-weight:500;src:url(assets/fonts/prompt-thai-500-normal.woff2);unicode-range:U+0E01-0E5B,U+200C-200D,U+25CC}
@font-face{font-family:Prompt;font-weight:800;src:url(assets/fonts/prompt-thai-800-normal.woff2);unicode-range:U+0E01-0E5B,U+200C-200D,U+25CC}
@font-face{font-family:Prompt;font-weight:500;src:url(assets/fonts/prompt-latin-500-normal.woff2);unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:Prompt;font-weight:800;src:url(assets/fonts/prompt-latin-800-normal.woff2);unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
html,body{margin:0;background:#020c22}
#root{position:relative;overflow:hidden;width:1920px;height:1080px;background:radial-gradient(110% 100% at 50% 35%,#0b4aa6 0%,#033a85 30%,#04215a 62%,#020c22 100%);font-family:"Prompt",sans-serif;color:#fff}
#stripes{position:absolute;left:-500px;top:0;width:2900px;height:1080px;transform:skewX(-28deg);background-image:linear-gradient(90deg,rgba(255,255,255,.05) 0 90px,rgba(255,255,255,0) 90px 260px);background-size:260px 100%;background-position:0 0}
#grid{position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:.5;background-image:linear-gradient(rgba(108,171,221,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(108,171,221,.07) 2px,transparent 2px);background-size:120px 120px}
#vig{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(120% 120% at 50% 50%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%)}
.sc{position:absolute;left:0;top:0;width:1920px;height:1080px}
.a{position:absolute;white-space:nowrap}
.c{left:0;right:0;text-align:center}
.hud{position:absolute;left:0;top:0;width:1920px;height:96px;background:linear-gradient(180deg,rgba(2,12,34,.92),rgba(2,12,34,.0))}
.hudl{left:64px;top:26px;font-size:30px;font-weight:800;line-height:1.5;letter-spacing:.5px}
.hudl i{display:inline-block;width:10px;height:38px;background:#6cabdd;margin-right:18px;vertical-align:-8px;border-radius:2px}
.hudr{right:64px;top:26px;font-size:28px;font-weight:500;line-height:1.5;color:#cfe6f7}
.dots{left:0;right:0;top:40px;text-align:center;height:20px}
.dots b{display:inline-block;width:46px;height:8px;border-radius:5px;background:rgba(255,255,255,.22);margin:0 7px}
.dots b.on{background:#6cabdd;box-shadow:0 0 16px #6cabdd}
.dots b.done{background:rgba(255,255,255,.7)}
.cap{left:150px;width:1620px;top:896px;height:132px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:52px;font-weight:500;line-height:1.45;background:rgba(2,10,28,.72);border-radius:22px;border-left:10px solid #6cabdd;box-sizing:border-box;padding:0 40px;white-space:normal}
.tag{font-size:34px;font-weight:800;line-height:1.5;letter-spacing:1px;color:#04122e;background:#fff;padding:2px 26px;border-radius:8px}
.tag.sky{background:#6cabdd;color:#04122e}
.h1{font-size:150px;font-weight:800;line-height:1.35}
.h2{font-size:92px;font-weight:800;line-height:1.4}
.h3{font-size:64px;font-weight:800;line-height:1.4}
.p{font-size:44px;font-weight:500;line-height:1.5;color:#dcebf8}
.s{font-size:32px;font-weight:500;line-height:1.5;color:#b5d3ee}
.sky{color:#6cabdd}.ice{color:#cfe6f7}.dk{color:#04122e}
.panel{background:rgba(3,18,48,.78);border:3px solid rgba(255,255,255,.22);border-radius:26px;box-sizing:border-box}
.pw{background:#fff;color:#04122e;border-radius:26px;box-sizing:border-box}
.row{display:flex;align-items:center;box-sizing:border-box;border-radius:20px;padding:0 34px;font-weight:800;line-height:1.4;background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.14)}
.pill{display:inline-block;width:92px;height:92px;line-height:92px;text-align:center;border-radius:20px;font-size:50px;font-weight:800;margin:0 8px;box-sizing:border-box}
.W{background:#6cabdd;color:#04122e}.D{background:#e8eef6;color:#04122e}.L{background:#050b18;color:#fff;border:3px solid rgba(255,255,255,.5)}
.pl{width:62px;height:62px;border-radius:50%;background:#0b57c2;border:5px solid #fff;box-sizing:border-box;box-shadow:0 8px 20px rgba(0,0,0,.45)}
.plt{font-size:27px;font-weight:800;line-height:1.4;text-align:center;width:190px;text-shadow:0 2px 8px #000}
.ch{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(90% 90% at 50% 45%,#0a4aa8 0%,#04215a 70%,#020c22 100%)}
.chn{font-size:200px;font-weight:800;color:rgba(108,171,221,.35);line-height:1.2}
.cht{font-size:132px;font-weight:800;line-height:1.4}
.bar{height:100%;border-radius:12px}
"""

ENGINE = r"""
const tl=gsap.timeline({paused:true});
const R=document.getElementById('root');
// เข้า: ทุก element ที่มี data-d
R.querySelectorAll('[data-d]').forEach(x=>{
  const d=parseFloat(x.dataset.d); const f=(x.dataset.from||'0|40').split('|').map(Number);
  tl.fromTo(x,{autoAlpha:0,x:f[0],y:f[1],scale:+(x.dataset.sc||.96)},{autoAlpha:1,x:0,y:0,scale:1,duration:+(x.dataset.dur||.55),ease:x.dataset.ease||'expo.out'},d);
  if(x.dataset.out){tl.to(x,{autoAlpha:0,duration:.3,ease:'power2.in'},parseFloat(x.dataset.out));}
});
R.querySelectorAll('[data-count]').forEach(x=>{
  const [f,t,d,pre,suf,at,dec]=x.dataset.count.split('|'); const o={v:+f}; const dc=+(dec||0);
  x.textContent=pre+(+f).toFixed(dc)+suf;
  tl.to(o,{v:+t,duration:+d,ease:'power2.out',onUpdate:()=>{x.textContent=pre+o.v.toFixed(dc)+suf}},+at);
});
R.querySelectorAll('[data-bar]').forEach(x=>{
  const [w,d,at]=x.dataset.bar.split('|');
  tl.fromTo(x,{width:'0%'},{width:w+'%',duration:+d,ease:'power3.out'},+at);
});
R.querySelectorAll('[data-wipe]').forEach(x=>{const at=+x.dataset.wipe; tl.fromTo(x,{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0% 0 0)',duration:+(x.dataset.wd||.9),ease:'power3.out'},at);});
R.querySelectorAll('[data-pulse]').forEach(x=>{
  const [at,n]=x.dataset.pulse.split('|');
  tl.to(x,{scale:1.07,duration:.4,ease:'sine.inOut',yoyo:true,repeat:+n},+at);
});
R.querySelectorAll('[data-glow]').forEach(x=>{
  const [at,n]=x.dataset.glow.split('|');
  tl.fromTo(x,{boxShadow:'0 0 0px 0px rgba(108,171,221,0)'},{boxShadow:'0 0 46px 12px rgba(108,171,221,.95)',duration:.5,yoyo:true,repeat:+n,ease:'sine.inOut'},+at);
});
// หัวข้อบท
R.querySelectorAll('.ch').forEach(x=>{
  const [a,b]=x.dataset.ch.split('|').map(Number);
  gsap.set(x,{autoAlpha:0});
  tl.set(x,{autoAlpha:1},a);
  const n=x.querySelector('.chn'),t=x.querySelector('.cht'),l=x.querySelector('.chl');
  tl.fromTo(n,{x:-120,autoAlpha:0},{x:0,autoAlpha:1,duration:.6,ease:'expo.out'},a);
  tl.fromTo(t,{x:140,autoAlpha:0},{x:0,autoAlpha:1,duration:.55,ease:'expo.out'},a+.08);
  tl.fromTo(l,{scaleX:0},{scaleX:1,duration:.6,ease:'expo.out',transformOrigin:'0% 50%'},a+.15);
  tl.to(x,{autoAlpha:0,y:-60,duration:.35,ease:'expo.in'},b);
  tl.set(x,{y:0},b+.4);
});
// คำบรรยาย
R.querySelectorAll('.cap').forEach(x=>{
  const [a,b]=x.dataset.cap.split('|').map(Number);
  gsap.set(x,{autoAlpha:0});
  tl.fromTo(x,{autoAlpha:0,y:12},{autoAlpha:1,y:0,duration:.12,ease:'power1.out'},a);
  tl.set(x,{autoAlpha:0},b);
});
// เส้นลายพื้นหลังเลื่อนต่อเนื่องข้ามการ์ด
tl.fromTo('#stripes',{backgroundPositionX:START*16},{backgroundPositionX:(START+DUR)*16,duration:DUR,ease:'none'},0);
// ออกท้ายบีต
if(!LAST){R.querySelectorAll('.sc > [data-d]').forEach(x=>{});}
EXTRA
tl.set({},{},DUR);
window.__timelines[ID]=tl;
"""


def e(cls, style, inner="", d=None, extra="", tag="div"):
    dd = f' data-d="{d}"' if d is not None else ""
    return f'<{tag} class="a {cls}" style="{style}"{dd} {extra}>{inner}</{tag}>'


def hud(k):
    idx = KEYS.index(k) if k in KEYS else -1
    dots = "".join(
        f'<b class="{"on" if i == idx else ("done" if i < idx else "")}"></b>' for i in range(8))
    return ('<div class="hud"></div>'
            '<div class="a hudl"><i></i>พรีเมียร์ลีก 2026/27 · นัดที่ 15</div>'
            f'<div class="a dots">{dots}</div>'
            '<div class="a hudr">12 ธ.ค. 2026 · ข้อมูลก่อนเกม</div>')


def caps(k):
    out = []
    for a, b, t in CAPS.get(k, []):
        out.append(f'<div class="a cap" data-cap="{A(k,a):.2f}|{A(k,b)+0.05:.2f}">{t}</div>')
    return "".join(out)


def chapter(k, n):
    a, b = HEAD_T[k]
    return (f'<div class="ch" data-ch="{A(k,a):.2f}|{A(k,b):.2f}">'
            f'<div class="a chn" style="left:150px;top:230px">{n:02d}</div>'
            f'<div class="a cht" style="left:150px;top:430px">{TITLES[k]}</div>'
            f'<div class="a chl" style="left:156px;top:640px;width:760px;height:10px;background:#6cabdd;border-radius:5px"></div>'
            '</div>')


def build(k, body, extra_js="", last=False):
    st, du = V_STARTS[k], DUR[k]
    n = ORDER.index(k)
    head = chapter(k, KEYS.index(k) + 1) if k in KEYS else ""
    html = ['<!doctype html><html lang="th"><head><meta charset="UTF-8"/>',
            '<meta name="viewport" content="width=1920, height=1080"/>',
            '<script src="cards/gsap.min.js"></script>', f'<style>{CSS}</style></head><body>',
            f'<div id="root" data-composition-id="{k}" data-start="0" data-width="1920" data-height="1080" data-duration="{du}" data-at="{st}">',
            '<div id="stripes"></div><div id="grid"></div><div id="vig"></div>',
            f'<div class="sc">{body}</div>', head, hud(k), caps(k), '</div><script>',
            f'const START={st},DUR={du},ID="{k}",LAST={str(last).lower()};',
            ENGINE.replace("EXTRA", extra_js), '</script></body></html>']
    Path(f"cards/{k}.html").write_text("\n".join(html))


# ------------------------------------------------------------------ ชิ้นส่วนกราฟิก
def pitch(x, y, w, h, d):
    """สนามด้านเดียว — โจมตีไปทางขวา"""
    sv = (f'<svg width="{w}" height="{h}" viewBox="0 0 1180 730" xmlns="http://www.w3.org/2000/svg">'
          '<defs><linearGradient id="pg" x1="0" x2="1"><stop offset="0" stop-color="#0a3f94"/><stop offset="1" stop-color="#0c4fae"/></linearGradient></defs>'
          '<rect width="1180" height="730" rx="26" fill="url(#pg)"/>'
          + "".join(f'<rect x="{i*118}" y="0" width="59" height="730" fill="rgba(255,255,255,.035)"/>' for i in range(10))
          + '<g fill="none" stroke="rgba(255,255,255,.6)" stroke-width="4">'
          '<rect x="14" y="14" width="1152" height="702" rx="16"/><line x1="590" y1="14" x2="590" y2="716"/>'
          '<circle cx="590" cy="365" r="92"/>'
          '<rect x="14" y="170" width="190" height="390"/><rect x="14" y="262" width="80" height="206"/>'
          '<rect x="976" y="170" width="190" height="390"/><rect x="1086" y="262" width="80" height="206"/>'
          '<path d="M204 300 A92 92 0 0 1 204 430"/><path d="M976 300 A92 92 0 0 0 976 430"/></g></svg>')
    return e("", f"left:{x}px;top:{y}px;width:{w}px;height:{h}px", sv, d)


PLAYERS = [  # ตำแหน่ง, ชื่อ(ละติน), x, y (พิกเซลสนาม 1180x730), ลำดับเข้า(เวลาเสียง)
    ("GK", "Martínez", 80, 365, 50.2),
    ("RB", "Acheampong", 300, 640, 51.45), ("CB", "Lacroix", 270, 470, 51.6),
    ("CB", "Colwill", 270, 260, 51.75), ("LB", "Chavarría", 300, 90, 51.9),
    ("DM", "Caicedo", 520, 470, 52.7), ("DM", "Lavia", 520, 260, 52.9),
    ("RW", "Neto", 790, 640, 53.4), ("AM", "Palmer", 810, 365, 53.6), ("LW", "Rogers", 790, 90, 53.8),
    ("ST", "Emegha", 1040, 365, 54.2),
]


def players(k, ox, oy, scale=1.0, d_off=0.0, only_xy=False, cls_extra=""):
    out = []
    for pos, nm, px, py, ta in PLAYERS:
        t = A(k, ta) + d_off
        x, y = ox + px * scale - 31, oy + py * scale - 31
        hl = ' style="background:#6cabdd"' if nm in ("Lacroix",) else ""
        out.append(e("pl", f"left:{x:.0f}px;top:{y:.0f}px", "", t, 'data-from="-60|0" data-sc=".3" data-dur=".7" data-ease="back.out(2)"'))
        out.append(e("plt", f"left:{x+31-95:.0f}px;top:{y+66:.0f}px", nm, t + .1, 'data-from="0|10"'))
    return "".join(out)


# ------------------------------------------------------------------ บีต
def b_intro():
    body = (
        e("a", "left:0;top:0;width:1920px;height:1080px;background:linear-gradient(100deg,transparent 0%,rgba(108,171,221,.0) 30%,rgba(255,255,255,.22) 50%,rgba(108,171,221,0) 70%,transparent 100%)", "", None,
          'id="sweep"') +
        e("c tag sky", "top:210px;left:760px;right:760px;text-align:center", "วิเคราะห์ก่อนเกม", .5) +
        e("c h1", "top:290px;font-size:210px;letter-spacing:2px", "เชลซี", .7, 'data-from="-300|0"') +
        e("c h2 sky", "top:520px;font-size:100px", "บุกเยือน แมนเชสเตอร์ ซิตี้", 1.5) +
        e("c p", "top:690px", "พรีเมียร์ลีก นัดที่ 15 · เอติฮัด สเตเดียม", 2.2) +
        e("c s", "top:770px", "12 ธันวาคม 2026 · เตะ 00.30 น. วันที่ 13 ตามเวลาไทย", 2.7) +
        e("", "left:360px;top:672px;width:1200px;height:8px;background:#fff;border-radius:4px", "", 1.2, 'data-from="0|0" data-sc="1"')
    )
    js = "tl.fromTo('#sweep',{x:-1920},{x:1920,duration:1.6,ease:'power2.inOut'},.2);"
    build("intro", body, js)


def team_block(x, name, code, mgr, role, d, light=False):
    bg = "linear-gradient(160deg,#6cabdd,#3f86c4)" if light else "linear-gradient(160deg,#0b57c2,#033a85)"
    fg = "#04122e" if light else "#fff"
    return (e("", f"left:{x}px;top:200px;width:620px;height:430px;border-radius:30px;background:{bg};box-shadow:0 20px 50px rgba(0,0,0,.45);border:3px solid rgba(255,255,255,.55)", "", d, 'data-from="0|60"') +
            e("", f"left:{x+28}px;top:222px;font-size:30px;font-weight:800;line-height:1.5;color:{'#6cabdd' if not light else '#04122e'};background:{'#fff' if not light else '#fff'};padding:0 18px;border-radius:8px", role, d + .3) +
            e("", f"left:{x}px;top:240px;width:620px;text-align:center;font-size:200px;font-weight:800;line-height:1.3;color:{fg}", code, d + .1, 'data-from="0|60"') +
            e("", f"left:{x}px;top:455px;width:620px;text-align:center;font-size:68px;font-weight:800;line-height:1.4;color:{fg}", name, d + .2, 'data-from="0|60"') +
            e("", f"left:{x}px;top:548px;width:620px;text-align:center;font-size:34px;font-weight:500;line-height:1.5;color:{fg};opacity:.92", f"ผู้จัดการทีม {mgr}", d + .6))


def b_s1():
    k = "s1"
    body = (
        team_block(130, "เชลซี", "CHE", "ชาบี อลอนโซ", "เยือน", A(k, 2.4), False) +
        team_block(1170, "แมนเชสเตอร์ ซิตี้", "MCI", "เอ็นโซ มาเรสกา", "เจ้าบ้าน", A(k, 3.9), True) +
        e("", "left:750px;top:320px;width:420px;text-align:center;font-size:150px;font-weight:800;line-height:1.3", "VS", A(k, 3.4), 'data-sc=".4" data-ease="back.out(2)"') +
        e("row", "left:130px;top:700px;width:760px;height:120px;font-size:44px", '<span style="color:#6cabdd;margin-right:20px">สนาม</span> เอติฮัด สเตเดียม', A(k, 6.0), 'data-from="-80|0"') +
        e("row", "left:930px;top:700px;width:860px;height:120px;font-size:44px", '<span style="color:#6cabdd;margin-right:20px">เวลา</span> 00.30 น. · 13 ธ.ค. (ไทย)', A(k, 7.95), 'data-from="80|0"')
    )
    build(k, body)


def b_s2():
    k = "s2"
    CX1, CX2 = 520, 1400
    hd = (e("", f"left:{CX1-200}px;top:184px;width:400px;text-align:center;font-size:44px;font-weight:800;line-height:1.4;color:#fff;background:#0b57c2;border-radius:14px", "เชลซี", A(k, 13.28)) +
          e("", f"left:{CX2-200}px;top:184px;width:400px;text-align:center;font-size:44px;font-weight:800;line-height:1.4;color:#04122e;background:#6cabdd;border-radius:14px", "แมนซิตี้", A(k, 13.28)))
    def line(y, label, a, b, d):
        return (e("", f"left:140px;top:{y}px;width:1640px;height:74px;background:rgba(255,255,255,.09);border-radius:16px", "", d, 'data-from="0|30"') +
                e("", f"left:{CX1-150}px;top:{y}px;width:300px;text-align:center;font-size:56px;font-weight:800;line-height:1.3;color:#fff", "", d + .05, f'data-count="0|{a}|1.0|||{d+.1:.2f}|0"') +
                e("", f"left:760px;top:{y}px;width:400px;text-align:center;font-size:36px;font-weight:500;line-height:2.05;color:#cfe6f7", label, d + .05) +
                e("", f"left:{CX2-150}px;top:{y}px;width:300px;text-align:center;font-size:56px;font-weight:800;line-height:1.3;color:#6cabdd", "", d + .05, f'data-count="0|{b}|1.0|||{d+.1:.2f}|0"'))
    rows = (e("tag sky", "top:128px;left:130px", "สถิติก่อนเกม", A(k, 13.28)) + hd +
            line(255, "อันดับ", 7, 2, A(k, 13.5)) + line(335, "แข่งขัน", 14, 14, A(k, 14.1)) +
            line(415, "คะแนน", 22, 27, A(k, 14.7)) + line(495, "ประตูที่ยิงได้", 27, 27, A(k, 15.3)))
    def form(y, name, res, d, color, note, nd):
        pills = "".join(f'<span class="pill {r}" data-d="{d+.12*i:.2f}" data-from="0|30" style="position:static;display:inline-block;width:80px;height:80px;line-height:80px;font-size:44px">{r}</span>' for i, r in enumerate(res))
        return (e("", f"left:140px;top:{y}px;width:1640px;height:132px;border-radius:20px;background:rgba(3,18,48,.7);border:2px solid rgba(255,255,255,.18)", "", d) +
                e("", f"left:170px;top:{y+18}px;font-size:42px;font-weight:800;line-height:1.5;color:{color}", name, d) +
                e("", f"left:170px;top:{y+76}px;font-size:24px;font-weight:500;line-height:1.5;color:#b5d3ee", "ฟอร์มลีก 6 นัด เก่า → ใหม่", d) +
                f'<div class="a" style="left:470px;top:{y+26}px;white-space:nowrap">{pills}</div>' +
                e("", f"left:1130px;top:{y+14}px;width:620px;font-size:30px;font-weight:500;line-height:1.5;color:#dcebf8;white-space:normal", note, nd, 'data-from="40|0"'))
    forms = (form(600, "เชลซี", "WLLLWW", A(k, 15.7), "#8fc0ea", "ชนะคริสตัล พาเลซ 2–1<br>ชนะลิเวอร์พูล 3–0 (ลีก 2 นัดล่าสุด)", A(k, 15.9)) +
             form(745, "แมนซิตี้", "LLDDWD", A(k, 18.9), "#6cabdd", "เสมอเบรนท์ฟอร์ด 1–1<br>แพ้บาร์เซโลนา 1–2 (แชมเปียนส์ลีก)", A(k, 20.0)))
    build(k, rows + forms)


def b_s3():
    k = "s3"
    cards = [("João Pedro", "ชูเอา เปโดร", "บาดเจ็บต้นขา", 28.2),
             ("Reece James", "รีซ เจมส์", "บาดเจ็บหัวเข่า", 29.5),
             ("Jorrel Hato", "จอร์เรล ฮาโต", "บาดเจ็บบริเวณหลัง", 30.7),
             ("Aaron Anselmino", "", "บาดเจ็บกล้ามเนื้อต้นขา", 32.0)]
    out = [e("tag", "top:128px;left:130px", "INJURY UPDATE · เชลซี", A(k, 25.62))]
    xs = [130, 530, 930, 1330]
    for i, (lat, th, why, ta) in enumerate(cards):
        x, t = xs[i], A(k, ta)
        out.append(e("panel", f"left:{x}px;top:200px;width:380px;height:520px", "", t, 'data-from="0|70"'))
        out.append(e("", f"left:{x+30}px;top:230px;width:100px;height:100px;border-radius:50%;background:#050b18;border:4px solid #fff", "", t + .1, 'data-sc=".3" data-ease="back.out(2)"'))
        out.append(e("", f"left:{x+30}px;top:230px;width:100px;text-align:center;font-size:80px;font-weight:800;line-height:1.2;color:#fff", "×", t + .15, 'data-sc=".3" data-ease="back.out(2)"'))
        if th:
            out.append(e("", f"left:{x+30}px;top:358px;width:330px;font-size:42px;font-weight:800;line-height:1.4;white-space:normal", th, t + .2))
            out.append(e("s", f"left:{x+30}px;top:418px;width:330px;color:#8fc0ea;white-space:normal", lat, t + .25))
        else:
            out.append(e("", f"left:{x+30}px;top:358px;width:330px;font-size:40px;font-weight:800;line-height:1.4;white-space:normal", lat, t + .2))
        out.append(e("", f"left:{x+30}px;top:500px;font-size:30px;font-weight:800;line-height:1.5;color:#04122e;background:#fff;padding:0 14px;border-radius:8px", "ยังไม่พร้อม", t + .35))
        out.append(e("", f"left:{x+30}px;top:565px;width:330px;font-size:36px;font-weight:500;line-height:1.5;white-space:normal;color:#dcebf8", why, t + .4))
    out.append(e("row", "left:130px;top:760px;width:790px;height:100px;font-size:34px", '<span style="color:#6cabdd;margin-right:16px">จับตา</span> Neto สะสมใบเหลือง 4 ใบ', A(k, 33.2), 'data-from="-60|0"'))
    out.append(e("row", "left:960px;top:760px;width:830px;height:100px;font-size:34px", '<span style="color:#6cabdd;margin-right:16px">จับตา</span> Emegha ยิง 4 ประตูจาก 5 นัดใน PL', A(k, 34.1), 'data-from="60|0"'))
    build(k, "".join(out))


def b_s4():
    k = "s4"
    body = (
        e("tag sky", "top:128px;left:130px", "ข่าวดี · แนวรับ", A(k, 38.3)) +
        e("panel", "left:130px;top:200px;width:1000px;height:640px", "", A(k, 38.5), 'data-from="-80|0"') +
        e("", "left:180px;top:225px;font-size:100px;font-weight:800;line-height:1.4", "แม็กซ็องซ์ ลาครัวซ์", A(k, 38.7), 'data-from="-80|0"') +
        e("", "left:180px;top:350px;font-size:44px;font-weight:500;line-height:1.5;color:#8fc0ea", "Maxence Lacroix · เซ็นเตอร์แบ็ก", A(k, 39.2)) +
        e("", "left:180px;top:440px;font-size:46px;font-weight:800;line-height:1.5;color:#04122e;background:#6cabdd;padding:4px 30px;border-radius:14px", "กลับมาพร้อมเป็นตัวเลือก", A(k, 40.55), 'data-glow="2.0|3"') +
        e("", "left:180px;top:545px;font-size:40px;font-weight:500;line-height:1.5;color:#dcebf8", "ฟื้นจากอาการบาดเจ็บต้นขาด้านหลัง", A(k, 40.9)) +
        e("", "left:180px;top:640px;font-size:40px;font-weight:800;line-height:1.5", "ตัวจริง?", A(k, 41.8)) +
        e("", "left:430px;top:640px;font-size:40px;font-weight:800;line-height:1.5;color:#04122e;background:#fff;padding:0 24px;border-radius:12px", "ยังไม่ยืนยัน", A(k, 42.3), 'data-pulse="2.9|3"') +
        e("", "left:180px;top:730px;font-size:34px;font-weight:500;line-height:1.5;color:#b5d3ee", "ติดตามว่าจะได้ออกสตาร์ตเป็นตัวจริงหรือไม่", A(k, 43.0))
    )
    # แนวรับ 4 คน + ตัวเลือกเพิ่ม
    bx, by = 1200, 200
    body += e("panel", f"left:{bx}px;top:{by}px;width:590px;height:640px", "", A(k, 44.9), 'data-from="80|0"')
    body += e("", f"left:{bx+30}px;top:{by+25}px;font-size:36px;font-weight:800;line-height:1.5;color:#6cabdd", "แนวรับ · ทางเลือก", A(k, 45.0))
    for i, (nm, hl) in enumerate([("Acheampong", 0), ("Lacroix", 1), ("Colwill", 0), ("Chavarría", 0)]):
        y = by + 110 + i * 125
        body += e("row", f"left:{bx+30}px;top:{y}px;width:530px;height:100px;font-size:40px;" + ("background:#6cabdd;color:#04122e;" if hl else ""),
                  nm + ('<span style="margin-left:auto;font-size:30px">กลับมา</span>' if hl else ""), A(k, 45.25 + .25 * i), 'data-from="60|0"')
    build(k, body)


def b_s5():
    k = "s5"
    px, py, sc = 90, 125, 0.96
    body = pitch(px, py, int(1180 * sc), int(730 * sc), A(k, 49.9))
    body += players(k, px, py, sc)
    body += e("", "left:1340px;top:150px;font-size:116px;font-weight:800;line-height:1.3;color:#fff;white-space:nowrap", "", A(k, 52.4), 'id="fm"')
    body += e("tag sky", "left:1340px;top:318px", "คาดการณ์ระบบ 4-2-3-1", A(k, 54.4))
    body += e("", "left:1340px;top:392px;font-size:32px;font-weight:500;line-height:1.5;color:#b5d3ee;white-space:normal;width:480px", "ไม่ใช่รายชื่อทางการ", A(k, 54.9))
    # โซนกลาง
    body += e("", f"left:{px+440*sc:.0f}px;top:{py+170*sc:.0f}px;width:{240*sc:.0f}px;height:{390*sc:.0f}px;border:5px solid #6cabdd;border-radius:24px;background:rgba(108,171,221,.18)", "", A(k, 54.95), f'data-glow="{A(k,55.0)}|3"')
    body += e("", f"left:{px+470*sc:.0f}px;top:{py+100*sc:.0f}px;font-size:30px;font-weight:800;line-height:1.5;color:#6cabdd;width:{300*sc:.0f}px;text-align:center;background:rgba(2,12,34,.78);border-radius:12px", "ปิดพื้นที่ตรงกลาง", A(k, 55.2))
    # ลดช่องว่างระหว่างแนวรับกับกองกลาง
    body += e("", f"left:{px+335*sc:.0f}px;top:{py+365*sc-5:.0f}px;width:{130*sc:.0f}px;height:10px;background:#fff;border-radius:5px", "", A(k, 56.6), 'data-from="40|0"')
    body += e("", f"left:{px+270*sc:.0f}px;top:{py+380*sc:.0f}px;width:{250*sc:.0f}px;text-align:center;font-size:28px;font-weight:800;line-height:1.4", "ลดช่องว่าง", A(k, 56.9))
    # สวนกลับ: ลูกศรแนวนอน
    def arrow(x1, y1, x2, d):
        return (f'<svg class="a" style="left:0;top:0;width:1920px;height:1080px" data-d="{d}" data-dur=".6" data-from="-50|0" data-sc="1" viewBox="0 0 1920 1080">'
                f'<line x1="{x1}" y1="{y1}" x2="{x2-6}" y2="{y1}" stroke="#fff" stroke-width="9" stroke-dasharray="22 14" stroke-linecap="round"/>'
                f'<polygon points="{x2},{y1} {x2-32},{y1-22} {x2-32},{y1+22}" fill="#fff"/></svg>')
    for nm, x, y, ta in (("Neto", 790, 640, 59.0), ("Rogers", 790, 90, 59.3), ("Emegha", 1040, 365, 59.6)):
        x1 = px + x * sc + 50
        x2 = px + (x + 200 if nm != "Emegha" else 1140) * sc
        body += arrow(int(x1), int(py + y * sc), int(x2), A(k, ta))
    body += e("", f"left:{px+700*sc:.0f}px;top:{py+560*sc:.0f}px;font-size:32px;font-weight:800;line-height:1.5;color:#04122e;background:#6cabdd;padding:0 16px;border-radius:10px", "สวนกลับ", A(k, 59.7))
    # ตำแหน่งที่ต้องติดตาม
    body += e("panel", "left:1340px;top:470px;width:480px;height:370px", "", A(k, 61.0), 'data-from="60|0"')
    body += e("", "left:1370px;top:490px;font-size:32px;font-weight:800;line-height:1.5;color:#6cabdd", "ตำแหน่งที่ต้องติดตาม", A(k, 61.1))
    for i, t in enumerate(["Lacroix", "Acheampong / Palestra", "Emegha / Welbeck"]):
        body += e("", f"left:1370px;top:{560+i*90}px;font-size:36px;font-weight:800;line-height:1.5", t, A(k, 61.3 + .35 * i), 'data-from="30|0"')
    body += e("", "left:1370px;top:810px;font-size:24px;font-weight:500;line-height:1.5;color:#b5d3ee", "", None)
    js = ("const fm=document.getElementById('fm'); fm.textContent='';"
          f"const o={{v:0}}; tl.to(o,{{v:1,duration:1.6,ease:'none',onUpdate:()=>{{const s='4-2-3-1'; fm.textContent=s.slice(0,Math.ceil(o.v*s.length))}}}},{A(k,52.5)});")
    build(k, body, js)


def b_s6():
    k = "s6"
    px, py, sc = 80, 125, 0.88
    body = pitch(px, py, int(1180 * sc), int(730 * sc), A(k, 66.4))
    for pos, nm, x, y, _ in PLAYERS:
        body += e("pl", f"left:{px+x*sc-28:.0f}px;top:{py+y*sc-28:.0f}px;width:56px;height:56px", "", A(k, 66.5), 'data-from="0|0" data-dur=".6" data-sc=".5"')
        body += e("plt", f"left:{px+x*sc-80:.0f}px;top:{py+y*sc+32:.0f}px;font-size:24px;width:160px", nm, A(k, 66.6), 'data-from="0|0"')
    body += e("", f"left:{px+430*sc:.0f}px;top:{py+170*sc:.0f}px;width:{250*sc:.0f}px;height:{390*sc:.0f}px;border:5px solid #6cabdd;border-radius:24px;background:rgba(108,171,221,.2)", "", A(k, 67.2), f'data-glow="{A(k,67.3)}|3"')
    body += e("", f"left:{px+205*sc:.0f}px;top:{py+195*sc:.0f}px;width:{185*sc:.0f}px;height:{360*sc:.0f}px;border:5px dashed #fff;border-radius:24px;background:rgba(255,255,255,.14)", "", A(k, 69.4), f'data-glow="{A(k,69.5)}|2"')
    hx, hy = px + 395 * sc, py + 365 * sc
    body += e("", f"left:{hx-34:.0f}px;top:{hy-34:.0f}px;width:68px;height:68px;border-radius:50%;background:#050b18;border:5px solid #fff", "", A(k, 71.15), 'data-sc=".3" data-ease="back.out(2)"')
    body += e("", f"left:{hx-34:.0f}px;top:{hy-34:.0f}px;width:68px;text-align:center;font-size:30px;font-weight:800;line-height:2.2", "9", A(k, 71.2))
    body += e("", f"left:{hx-62:.0f}px;top:{hy-62:.0f}px;width:124px;height:124px;border-radius:50%;border:4px solid #fff", "", A(k, 71.4), f'data-pulse="{A(k,71.5)}|3"')
    rx, rw = 1170, 650
    body += e("tag sky", f"left:{rx}px;top:128px", "จุดตัดสินเกม", A(k, 66.7))
    items = [("1", "คุมแดนกลาง", 67.2), ("2", "ไม่เสียบอลในพื้นที่อันตราย", 69.4), ("3", "ระวัง Haaland เข้าทำ", 71.2)]
    for i, (n, t, ta) in enumerate(items):
        body += e("row", f"left:{rx}px;top:{200+i*130}px;width:{rw}px;height:108px;font-size:38px", f'<span style="color:#6cabdd;margin-right:22px;font-size:52px">{n}</span>{t}', A(k, ta), f'data-from="60|0" data-out="{A(k,73.6)}"')
    stats = [("24", "ประตูที่เสีย / 14 นัด", 73.7), ("4/6", "แพ้เกมเยือนในลีก", 74.45), ("10", "นัดที่ไม่ชนะซิตี้ใน PL", 75.2)]
    for i, (v, t, ta) in enumerate(stats):
        y = 200 + i * 150
        body += e("panel", f"left:{rx}px;top:{y}px;width:{rw}px;height:128px", "", A(k, ta), 'data-from="60|0"')
        body += e("", f"left:{rx+20}px;top:{y}px;width:210px;font-size:72px;font-weight:800;line-height:1.75;color:#6cabdd;text-align:center", v, A(k, ta) + .1)
        body += e("", f"left:{rx+250}px;top:{y+36}px;font-size:34px;font-weight:800;line-height:1.5;color:#fff", t, A(k, ta) + .15)
    body += e("", f"left:{rx}px;top:660px;width:{rw}px;text-align:center;font-size:42px;font-weight:800;line-height:1.5;color:#04122e;background:#fff;padding:6px 0;border-radius:16px", "รักษาระเบียบเกมรับ → ลุ้นเก็บแต้ม", A(k, 75.8), 'data-from="0|40"')
    build(k, body)


def b_s7():
    k = "s7"
    t0 = A(k, 80.7)
    body = e("tag sky", "top:128px;left:130px", "WIN PROBABILITY · ตัวเลขจาก Opta", t0)
    body += e("panel", "left:130px;top:195px;width:1660px;height:300px", "", t0, 'data-from="0|60"')
    bar_x, bar_y, bar_w, bar_h = 180, 345, 1560, 100
    segs = [("แมนซิตี้ชนะ", 56.6, "#6cabdd", "#04122e", 81.6, "border-radius:16px 0 0 16px"),
            ("เสมอ", 22.5, "#e8eef6", "#04122e", 85.2, ""),
            ("เชลซีชนะ", 20.9, "#1458c4", "#ffffff", 85.7, "border-radius:0 16px 16px 0")]
    xacc = 0
    for nm, v, col, fc, ta, rad in segs:
        w = bar_w * v / 100
        td = A(k, ta)
        body += e("", f"left:{bar_x+xacc:.0f}px;top:{bar_y}px;width:{w:.0f}px;height:{bar_h}px;background:{col};{rad}", "", None, f'data-wipe="{td}" data-wd="1.0"')
        body += e("", f"left:{bar_x+xacc:.0f}px;top:{bar_y+4}px;width:{w:.0f}px;text-align:center;font-size:64px;font-weight:800;line-height:1.4;color:{fc}", "", td + .1, f'data-count="0|{v}|1.2|||{td+.1:.2f}|1" data-from="0|0" data-sc="1"')
        body += e("", f"left:{bar_x+xacc:.0f}px;top:{bar_y-78}px;width:{w:.0f}px;text-align:center;font-size:38px;font-weight:800;line-height:1.5;color:#fff", nm, td, 'data-from="0|20"')
        xacc += w
    body += e("", "left:180px;top:452px;font-size:26px;font-weight:500;line-height:1.5;color:#b5d3ee", "แบบจำลอง Opta · หน่วย %", t0 + .8)
    body += e("", f"left:{bar_x+bar_w*.566-6:.0f}px;top:{bar_y-12}px;width:{bar_w*.434+12:.0f}px;height:{bar_h+24}px;border:5px solid #fff;border-radius:20px", "", A(k, 86.2), f'data-glow="{A(k,86.25)}|1"')
    sx = A(k, 87.09)
    body += e("panel", "left:130px;top:525px;width:1660px;height:345px", "", sx, 'data-from="0|60"')
    body += e("", "left:180px;top:548px;font-size:32px;font-weight:800;line-height:1.5;color:#6cabdd", "SCORE PREDICTION · สกอร์ที่ผู้จัดทำคาดการณ์", sx + .1)
    body += e("", "left:170px;top:655px;width:580px;text-align:right;font-size:62px;font-weight:800;line-height:1.5", "แมนซิตี้", sx + .2, 'data-from="-60|0"')
    body += e("", "left:770px;top:615px;width:380px;text-align:center;font-size:170px;font-weight:800;line-height:1.3;color:#fff", "1 – 1", sx + .35, 'data-sc=".3" data-ease="back.out(2)"')
    body += e("", "left:1170px;top:655px;width:560px;text-align:left;font-size:62px;font-weight:800;line-height:1.5", "เชลซี", sx + .2, 'data-from="60|0"')
    body += e("", "left:180px;top:805px;font-size:28px;font-weight:500;line-height:1.5;color:#b5d3ee", "ความคิดเห็นของผู้จัดทำ ไม่ใช่ผลการแข่งขันจริง", sx + .8)
    body += e("", "left:1130px;top:800px;font-size:30px;font-weight:800;line-height:1.5;color:#04122e;background:#fff;padding:0 22px;border-radius:12px", "✓ ตรวจรายชื่อจริงก่อนเริ่มเกม", A(k, 89.7), 'data-from="0|20"')
    build(k, body)


def b_s8():
    k = "s8"
    body = (
        e("c h1", "top:190px;font-size:150px", "ร่วมลุ้น", A(k, 95.3), 'data-sc=".6" data-ease="back.out(1.6)"') +
        e("c h2 sky", "top:360px;font-size:96px", "สิงห์บลูส์", A(k, 95.6)) +
        e("c p", "top:530px;font-size:50px", "เชลซี · เยือน เอติฮัด สเตเดียม", A(k, 97.0)) +
        e("c h3", "top:605px;font-size:70px", "00.30 น. คืนวันที่ 12 ธ.ค. → 13 ธ.ค.", A(k, 97.9)) +
        e("c s", "top:740px;font-size:30px", "ตรวจสถานะนักเตะและรายชื่อทางการก่อนเริ่มเกม", A(k, 99.9)) +
        e("c s", "top:810px;font-size:24px;color:#8fb4d6", "ข้อมูลอ้างอิงจากสรุปข่าวก่อนเกม (mancity.com, Goal, Dongqiudi, Read Chelsea, The Analyst/Opta) · ตัวเลขยังไม่ได้ตรวจกับต้นทางซ้ำ", A(k, 100.4))
    )
    build(k, body, last=True)


if __name__ == "__main__":
    b_intro(); b_s1(); b_s2(); b_s3(); b_s4(); b_s5(); b_s6(); b_s7(); b_s8()
    sb = {"title": "Chelsea @ Man City 2026-12-12", "aspect": "16:9", "vo": "audio/vo_pad.mp3",
          "music": {"src": "audio/music/bed.wav", "gain_db": -16, "duck_db": -9}, "cuts_ok": [], "beats": []}
    for k in ORDER:
        sb["beats"].append({"card": f"cards/{k}.html", "render": f"renders/{k}.mp4", "at": V_STARTS[k], "duration": DUR[k], "why": k,
                            "sound": {"music": "bed", "sfx": []}})
    sfx = json.load(open("sfx_plan.json")) if Path("sfx_plan.json").exists() else {}
    for b in sb["beats"]:
        b["sound"]["sfx"] = sfx.get(b["why"], [])
    json.dump(sb, open("storyboard.json", "w"), ensure_ascii=False, indent=1)
    print({k: (V_STARTS[k], DUR[k]) for k in ORDER}, "total", TOTAL)
