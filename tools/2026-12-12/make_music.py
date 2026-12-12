#!/usr/bin/env python3
"""ดนตรีประกอบสังเคราะห์เอง (original) แนวสปอร์ตบรอดแคสต์ 120 BPM — ไม่ใช้ตัวอย่างเพลงของใคร ไม่มีปัญหาลิขสิทธิ์"""
import numpy as np, wave, sys
from scipy.signal import butter, lfilter
SR=44100; BPM=120; BEAT=60/BPM; LEN=113.0; HIT=4.0   # HIT = เวลาที่เสียงพากย์/ภาพหลักเริ่ม (ดาวน์บีตแรก)
N=int(LEN*SR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR); 
    if i>=N: return
    s=sig[:N-i]*g; L[i:i+len(s)]+=s*(1-max(pan,0)); R[i:i+len(s)]+=s*(1+min(pan,0))
def lp(x,f,o=2): b,a=butter(o,f/(SR/2),'low'); return lfilter(b,a,x)
def hp(x,f,o=2): b,a=butter(o,f/(SR/2),'high'); return lfilter(b,a,x)
def env(n,a,d): 
    t=np.arange(n)/SR; return np.minimum(t/max(a,1e-4),1)*np.exp(-t/d)
def kick(g=1):
    n=int(.34*SR); t=np.arange(n)/SR; f=45+110*np.exp(-t*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)*g + 0.0
def clap(g=1):
    n=int(.22*SR); x=hp(rng.standard_normal(n),900); 
    e=np.zeros(n); t=np.arange(n)/SR
    for o in (0,.012,.024): e+=np.where(t>=o,np.exp(-(t-o)*60),0)
    return lp(x,7500)*e*.5*g
def hat(g=1,open_=False):
    n=int((.22 if open_ else .05)*SR); x=hp(rng.standard_normal(n),7000,3); return x*np.exp(-np.arange(n)/SR*(18 if open_ else 90))*.35*g
def saw(f,n,det=0.0):
    t=np.arange(n)/SR; return 2*((t*f*(1+det))%1)-1
def bass(f,dur,g=1):
    n=int(dur*SR); x=lp(saw(f,n)+.6*np.sin(2*np.pi*f*np.arange(n)/SR),420)*env(n,.004,dur*.9); return x*.55*g
def pad(freqs,dur,g=1):
    n=int(dur*SR); x=np.zeros(n)
    for f in freqs:
        for d in (-.006,0,.006): x+=saw(f,n,d)
    x=lp(x/ (len(freqs)*3),1800)
    e=np.minimum(np.arange(n)/SR/0.6,1)*np.minimum((n-np.arange(n))/SR/0.4,1)
    return x*e*.8*g
def pluck(f,g=1):
    n=int(.28*SR); t=np.arange(n)/SR; x=(saw(f,n)*.6+np.sign(np.sin(2*np.pi*f*t))*.25); return lp(x,3500)*np.exp(-t*14)*.5*g
def noise_riser(dur,g=1):
    n=int(dur*SR); x=rng.standard_normal(n); t=np.arange(n)/SR
    y=np.zeros(n); 
    # ไล่ cutoff ขึ้นเป็นช่วงๆ
    seg=n//24
    for k in range(24):
        fc=300*(1.19**k); y[k*seg:(k+1)*seg]=hp(x[k*seg:(k+1)*seg],min(fc,14000),2)
    return y*(t/dur)**2*.5*g
def sweep(dur,f0,f1,g=1):
    n=int(dur*SR); t=np.arange(n)/SR; f=f0*(f1/f0)**(t/dur); return lp(np.sin(2*np.pi*np.cumsum(f)/SR)+.5*saw(f[-1]*0+f[len(f)//2],n)*0,6000)*(t/dur)**1.5*.4*g
def crash(g=1):
    n=int(2.6*SR); x=hp(rng.standard_normal(n),3500,2); return x*np.exp(-np.arange(n)/SR*2.2)*.55*g
CH=[([164.81,196.0,246.94],82.41),([130.81,164.81,196.0],65.41),([196.0,246.94,293.66],98.0),([146.83,185.0,220.0],73.42)]
# 1) อินโทร 0..HIT : ไรเซอร์ + สวีป แล้วกระแทกที่ HIT
add(noise_riser(HIT-.1),0.0,0,0.9); add(sweep(HIT-.1,110,1100),0.0,0,0.9)
add(crash(),HIT,0,1.0); add(kick(1.3),HIT,0,1.0)
# 2) ตัวเพลง ตั้งแต่ HIT ถึง LEN-3
t0=HIT; bars=int((LEN-3-HIT)/(BEAT*4))
for b in range(bars):
    tb=t0+b*BEAT*4; ch,rt=CH[b%4]
    sec=tb-HIT
    add(pad(ch,BEAT*4+.3,0.85 if sec>8 else 1.0),tb,0,0.55)
    for q in range(4):
        tq=tb+q*BEAT
        add(kick(1.0 if sec>10 else .8),tq,0,.9)
        if sec>14 and q in (1,3): add(clap(),tq,0.1,.8)
        for e8 in (0,.5):
            te=tq+e8*BEAT
            add(bass(rt*(2 if (q+int(e8*2))%4==3 else 1),BEAT*.45),te,0,.8 if e8 else .95)
        add(hat(1.0),tq+BEAT*.5,0.25,.7)
        if sec>10: add(hat(.6),tq,-0.25,.5)
    if sec>20:   # อาร์เปจจิโอ 8 ส่วน
        notes=[ch[0]*2,ch[1]*2,ch[2]*2,ch[1]*2,ch[2]*2,ch[0]*4,ch[2]*2,ch[1]*2]
        for k,nf in enumerate(notes): add(pluck(nf),tb+k*BEAT/2,(-.3 if k%2 else .3),.45 if sec<60 else .55)
# 3) ไรเซอร์ก่อนบทสรุป (V=81.63) และกระแทกท้ายเสียง
add(noise_riser(2.0,0.8),79.63,0,0.7); add(crash(),81.63,0,0.55)
add(crash(),96.27,0,0.45)
# 4) จบ: คอร์ดค้างแล้วเฟด
add(pad([164.81,196.0,246.94,329.63],LEN-(LEN-3.5)+1,1.0),LEN-4.5,0,.6)
# เฟดท้าย 3 วิ
fade=np.ones(N); k=int(3.2*SR); fade[-k:]=np.linspace(1,0,k)
L*=fade; R*=fade
m=max(abs(L).max(),abs(R).max()); L/=m; R/=m
out=(np.stack([L,R],1)*0.85*32767).astype('<i2')
with wave.open('audio/music/bed.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print("ok",N/SR)
