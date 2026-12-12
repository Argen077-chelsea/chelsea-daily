import json,sys
sys.path.insert(0,'tools')
import gen_cards as G
O=G.OFF
def v(a): return round(a+O,2)
P={k:[] for k in G.ORDER}
def add(a,role,db=None,alt=None):
    t=v(a)
    for k in reversed(G.ORDER):
        if t>=G.V_STARTS[k]-1e-6:
            d={"role":role,"at":t}
            if db is not None: d["volume_db"]=db
            if alt: d["alt"]=alt
            P[k].append(d); return
# อินโทร + เปลี่ยนฉาก
add(-4.0+0.3,"whoosh",-8); add(-0.5,"whoosh",-6)
for k,(a,b) in G.HEAD_T.items():
    add(a,"whoosh",-9); add(b-0.1,"click",-5)
# s1
add(2.4,"deal",-9); add(3.9,"deal",-9); add(6.0,"click",-4); add(7.95,"click",-4)
# s2
for a in (13.5,14.1,14.7,15.3): add(a,"ding",-9)
add(15.7,"flip",-10); add(18.9,"flip",-10)
# s3
for a in (28.2,29.5,30.7,32.0): add(a,"deal",-9)
add(33.2,"click",-4); add(34.1,"click",-4)
# s4
add(38.7,"flip",-10); add(40.55,"toggle",-8); add(42.3,"click",-4); add(44.95,"flip",-10)
# s5
add(51.45,"deal",-9); add(52.5,"type",-10); add(53.4,"deal",-10); add(54.95,"toggle",-9); add(56.6,"click",-4); add(59.0,"whoosh",-10); add(61.0,"flip",-10)
# s6
add(66.5,"deal",-10); add(67.2,"toggle",-9); add(69.4,"toggle",-9); add(71.15,"click",-6); add(73.7,"ding",-9); add(74.45,"ding",-9); add(75.2,"ding",-9); add(75.8,"toggle",-9)
# s7
add(80.7,"flip",-10); add(81.6,"whoosh",-10); add(85.2,"click",-4); add(85.7,"click",-4); add(87.09,"deal",-9); add(87.5,"ding",-12); add(89.7,"toggle",-9)
# s8
add(95.3,"whoosh",-10); add(97.9,"ding",-9); add(100.2,"tapestop",-18)
json.dump(P,open('sfx_plan.json','w'),indent=1,ensure_ascii=False)
print({k:len(x) for k,x in P.items()})
