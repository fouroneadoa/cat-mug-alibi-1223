#!/usr/bin/env python3
"""Rainy-teal breakfast alibi: a tuxedo cat, a tipped coral mug, one coffee trail.
Stdlib-only painter. Supersampled 2x, then box-downsampled to 1024x1024 PNG.
"""
import os, math, random, struct, zlib

S = 2
W = H = 1024 * S
rng = random.Random(20261223)
buf = bytearray(W * H * 3)

def clamp(v): return 0 if v < 0 else 255 if v > 255 else int(v)
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def px(x, y, col, a=1.0):
    if x < 0 or y < 0 or x >= W or y >= H or a <= 0: return
    i = (y * W + x) * 3
    if a >= 1:
        buf[i], buf[i+1], buf[i+2] = clamp(col[0]), clamp(col[1]), clamp(col[2])
    else:
        buf[i] = clamp(buf[i] * (1-a) + col[0] * a)
        buf[i+1] = clamp(buf[i+1] * (1-a) + col[1] * a)
        buf[i+2] = clamp(buf[i+2] * (1-a) + col[2] * a)

def span(x0, x1, y, col, a=1.0):
    if y < 0 or y >= H: return
    x0 = max(0, int(x0)); x1 = min(W, int(x1))
    if x1 <= x0: return
    i0 = (y * W + x0) * 3; i1 = (y * W + x1) * 3
    if a >= 1:
        buf[i0:i1] = bytes((clamp(col[0]), clamp(col[1]), clamp(col[2]))) * (x1-x0)
    else:
        r,g,b = col
        for i in range(i0, i1, 3):
            buf[i] = clamp(buf[i]*(1-a)+r*a); buf[i+1] = clamp(buf[i+1]*(1-a)+g*a); buf[i+2] = clamp(buf[i+2]*(1-a)+b*a)

def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(max(0,int(y0*S)), min(H,int(y1*S))):
        span(x0*S, x1*S, y, col, a)

def vgrad(x0, y0, x1, y1, top, bot):
    for y in range(max(0,int(y0*S)), min(H,int(y1*S))):
        span(x0*S, x1*S, y, mix(top, bot, (y/S-y0)/max(1,y1-y0)))

def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    if rx <= 0 or ry <= 0: return
    for y in range(int((cy-ry)*S), int((cy+ry)*S)):
        dy = (y/S - cy) / ry
        if abs(dy) >= 1: continue
        dx = rx * math.sqrt(1-dy*dy)
        span((cx-dx)*S, (cx+dx)*S, y, col, a)

def poly(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)*S), int(max(ys)*S)):
        yy = y/S + 0.25; nodes = []
        for i in range(len(pts)):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy-y1)/(y2-y1)*(x2-x1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            span(nodes[i]*S, nodes[i+1]*S, y, col, a)

def blob(cx, cy, rx, ry, col, a=1.0, wob=0.16, seed=1):
    r = random.Random(seed); pts = []
    ph = [r.uniform(0,6.28) for _ in range(3)]
    for i in range(72):
        t = i/72*2*math.pi
        k = 1 + wob*0.5*math.sin(3*t+ph[0]) + wob*0.35*math.sin(5*t+ph[1]) + wob*0.25*math.sin(8*t+ph[2])
        pts.append((cx+math.cos(t)*rx*k, cy+math.sin(t)*ry*k))
    poly(pts, col, a)

def line(x1,y1,x2,y2,col,width=3,a=1.0):
    n = max(2,int(math.hypot(x2-x1,y2-y1)*1.2))
    for i in range(n+1):
        t=i/n
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, width/2, width/2, col, a)

def bez(p0,p1,p2,p3,col,width=3,a=1.0):
    prev=p0
    for i in range(1,61):
        t=i/60; u=1-t
        p=(u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
           u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])
        line(prev[0],prev[1],p[0],p[1],col,width,a); prev=p

def arc(cx,cy,rx,ry,a0,a1,col,width=3,alpha=1.0):
    prev=None
    for i in range(91):
        t=a0+(a1-a0)*i/90
        p=(cx+math.cos(t)*rx, cy+math.sin(t)*ry)
        if prev: line(prev[0],prev[1],p[0],p[1],col,width,alpha)
        prev=p

# ---------- world: rainy teal morning, warm lamp from the right ----------
TEAL_D=(24,74,82); TEAL=(43,112,116); TEAL_L=(112,168,158)
CREAM=(250,238,214); PAPER=(244,226,196); INK=(28,34,40)
CORAL=(224,92,64); CORAL_D=(168,54,42); COFFEE=(62,32,18); COFFEE_L=(112,62,30)
FUR=(38,42,52); FUR_L=(74,82,98); AMBER=(238,164,44)

def background():
    vgrad(0,0,1024,1024,(30,92,102),(18,58,70))
    # wallpaper diamonds, hand-printed feel
    for gy in range(0,700,64):
        for gx in range(0,1024,64):
            cx,cy=gx+32+((gy//64)%2)*32,gy+32
            poly([(cx,cy-13),(cx+10,cy),(cx,cy+13),(cx-10,cy)],(255,255,255),0.055)
    # arched rainy window, back layer (right)
    poly([(640,560),(640,170),(700,84),(860,64),(950,150),(950,560)],(16,48,58))
    poly([(660,545),(660,185),(712,108),(848,90),(928,168),(928,545)],(174,205,198))
    vgrad(660,90,928,545,(196,222,210),(126,168,166))
    poly([(660,90),(712,90),(660,190)],(28,88,98)); poly([(928,90),(876,90),(928,190)],(28,88,98))
    # rainy rooftops outside
    poly([(660,545),(660,430),(740,380),(820,430),(820,545)],(74,116,120),0.75)
    poly([(790,545),(790,455),(880,405),(928,440),(928,545)],(58,98,108),0.8)
    for i in range(90):  # rain streaks
        x=rng.uniform(668,920); y=rng.uniform(110,520); ln=rng.uniform(18,46)
        line(x,y,x-7,y+ln,(240,250,246),1.6,0.5)
    for i in range(46):  # droplets
        ellipse(rng.uniform(670,920),rng.uniform(115,535),rng.uniform(2,5),rng.uniform(3,7),(245,252,248),0.55)
    line(794,92,794,545,(22,60,70),13); line(660,322,928,322,(22,60,70),11)
    arc(794,300,134,214,math.pi,2*math.pi,(22,60,70),13)
    # shelf + jars, back-left
    rect(52,238,470,256,(92,58,38)); rect(52,256,470,266,(62,38,26))
    for (x,w,h,c) in [(84,62,104,(196,120,72)),(164,52,82,(238,214,170)),(232,70,118,(128,164,140)),(322,54,88,(224,92,64)),(392,60,102,(240,196,110))]:
        rect(x,238-h,x+w,238,c); rect(x-3,238-h-14,x+w+3,238-h,(52,40,34))
        rect(x+8,238-h+16,x+w-8,238-18,(255,248,230),0.28)
    # hanging plant, foreground top-left
    line(118,0,118,92,(40,34,28),4)
    blob(118,128,86,58,(44,112,76),1,0.28,7); blob(86,112,58,44,(62,140,88),1,0.3,8); blob(154,116,54,40,(34,94,64),1,0.3,9)
    for i in range(26):
        x=rng.uniform(48,192); y=rng.uniform(86,168)
        ellipse(x,y,rng.uniform(9,20),rng.uniform(5,9),(92,168,104),0.8,rng.uniform(-0.8,0.8))
    for i in range(9):  # trailing vines
        x=58+i*16; bez((x,160),(x-14,220),(x+18,268),(x-6,318+rng.uniform(0,50)),(52,128,82),3,0.9)
        ellipse(x-6,300+rng.uniform(0,40),11,6,(84,156,96),0.9,0.6)
    # warm lamp glow from right (directed light)
    for r in (430,320,220):
        ellipse(980,300,r,r*0.82,(255,196,110),0.05)
    ellipse(968,268,54,74,(255,214,140)); poly([(918,300),(1018,300),(992,196),(944,196)],(246,168,84))
    line(968,300,968,560,(44,36,30),8)

def table():
    # mid/foreground: honey-oak table with perspective
    poly([(0,640),(1024,600),(1024,1024),(0,1024)],(176,118,70))
    poly([(0,640),(1024,600),(1024,660),(0,712)],(204,144,88))
    for i,y in enumerate(range(700,1024,58)):
        bez((0,y),(300,y-16),(700,y-26),(1024,y-42),(128,82,46),3,0.55)
    for i in range(130):  # wood grain
        x=rng.uniform(0,1024); y=rng.uniform(660,1010)
        line(x,y,x+rng.uniform(50,190),y-rng.uniform(2,12),(146,96,54),1.7,0.35)
    # checked cloth runner under the crime scene
    poly([(120,900),(900,842),(980,1006),(60,1024)],(240,228,204))
    for i in range(9):
        x=120+i*96; line(x,900-i*7,x-42,1024,(196,74,58),7,0.5)
    for i in range(3):
        y=918+i*38; line(92,y,952,y-58,(196,74,58),6,0.42)
    # long shadows cast left by lamp light
    blob(430,922,330,52,(128,84,52),1,0.1,21)
    blob(760,902,210,38,(132,88,54),1,0.1,22)

def cat():
    # tail curling round the front, white tip
    bez((210,850),(90,880),(96,968),(250,972),FUR,58)
    bez((210,850),(90,880),(96,968),(250,972),FUR_L,20,0.5)
    ellipse(258,970,44,30,CREAM,1,-0.2)
    # seated body (tuxedo)
    blob(392,742,238,238,FUR,1,0.06,31)
    blob(392,742,238,238,(0,0,0),0.0,0.06,31)
    ellipse(300,700,150,220,(52,60,76),1,0.25)   # lamp-side modelling
    ellipse(500,720,120,210,(30,34,44),1,-0.2)    # shadow side
    # cream chest bib
    blob(398,770,118,178,CREAM,1,0.12,32)
    blob(398,735,92,140,(255,246,226),0.85,0.12,33)
    # front legs + paws; right-front paw is coffee-stained (the evidence)
    blob(300,872,58,96,FUR,1,0.08,34); blob(492,872,58,96,FUR,1,0.08,35)
    ellipse(292,958,66,34,CREAM); ellipse(500,958,66,34,(214,178,140))
    blob(500,950,58,30,COFFEE_L,0.85,0.25,36)
    for dx in (-34,-12,12,34):
        line(292+dx,940,292+dx,966,(150,130,112),3,0.8)
        line(500+dx,940,500+dx,966,COFFEE,3,0.9)
    # ears
    poly([(238,318),(196,128),(356,216)],FUR); poly([(252,292),(228,176),(326,228)],(238,164,158))
    poly([(520,214),(586,116),(580,330)],FUR); poly([(528,238),(562,172),(556,296)],(238,164,158))
    # huge head
    blob(398,420,232,208,FUR,1,0.045,41)
    ellipse(300,372,150,150,(54,62,80),1,0.4)
    ellipse(512,452,110,140,(30,34,44),1,-0.3)
    # white muzzle blaze
    blob(430,522,142,104,CREAM,1,0.1,42)
    ellipse(425,470,86,74,(255,248,232),0.9)
    # fur strokes over dark coat
    for i in range(130):
        x=rng.uniform(180,620); y=rng.uniform(250,940)
        if ((x-398)/232)**2+((y-420)/208)**2<1 or ((x-392)/238)**2+((y-742)/238)**2<1:
            if ((x-398)/118)**2+((y-770)/178)**2<0.9: continue
            if ((x-430)/150)**2+((y-522)/112)**2<1: continue
            line(x,y,x+rng.uniform(-5,9),y+rng.uniform(8,20),(96,108,130),1.6,0.28)
    # raised oath paw, pads to camera: "I swear"
    bez((560,720),(668,650),(682,566),(656,496),FUR,72)
    bez((560,720),(668,650),(682,566),(656,496),FUR_L,24,0.45)
    ellipse(652,470,62,72,CREAM,1,-0.15)
    ellipse(652,494,30,24,(232,150,146))            # main pad
    for (dx,dy) in [(-40,-28),(-14,-42),(14,-42),(40,-28)]:
        ellipse(652+dx,470+dy,13,17,(238,164,158),1,dx/90)
    # innocent brows, raised high
    arc(318,352,58,30,math.pi*1.08,math.pi*1.92,CREAM,9,0.95)
    arc(512,352,58,30,math.pi*1.08,math.pi*1.92,CREAM,9,0.95)
    # enormous amber eyes, pupils slid hard right toward the mug he never touched
    for cx in (318,512):
        ellipse(cx,424,62,70,(255,252,240))
        ellipse(cx+20,418,40,52,AMBER)
        ellipse(cx+30,418,19,38,INK)
        ellipse(cx+38,396,11,14,(255,255,255))
        ellipse(cx+12,442,6,8,(255,255,255),0.9)
        arc(cx,424,62,70,math.pi*1.02,math.pi*1.98,INK,7)
    # nose + tiny flat "who, me?" mouth
    poly([(404,506),(452,506),(428,532)],(224,120,122))
    arc(410,540,24,18,0.15*math.pi,0.95*math.pi,(120,72,70),5)
    arc(452,540,24,18,0.05*math.pi,0.85*math.pi,(120,72,70),5)
    ellipse(318,532,42,20,(244,168,150),0.5); ellipse(548,532,42,20,(244,168,150),0.5)
    # whiskers
    for sgn in (-1,1):
        for i,dy in enumerate((-16,2,20)):
            bez((428+sgn*54,522+dy),(428+sgn*150,506+dy*2),(428+sgn*230,522+dy*3),(428+sgn*292,500+dy*4),(255,250,238),3.2,0.9)
    # one coffee drip on the chin he cannot explain
    ellipse(466,584,9,15,COFFEE,0.95); line(466,562,466,578,COFFEE,5,0.9)

def mug_and_spill():
    # coffee river first, under mug
    blob(770,918,238,62,COFFEE,0.96,0.22,51)
    blob(742,906,190,44,COFFEE_L,0.75,0.25,52)
    blob(700,892,110,26,(150,92,48),0.55,0.3,53)
    for (x,y,r) in [(560,930,16),(612,958,11),(936,962,14),(972,918,9),(520,900,8)]:
        blob(x,y,r,r*0.55,COFFEE,0.9,0.3,x)
    # paw-print trail from spill straight to the stained paw
    for i,(x,y) in enumerate([(648,918),(596,938),(548,922)]):
        ellipse(x,y,17,13,COFFEE,0.92,0.4)
        for dx in (-16,-6,6,16):
            ellipse(x+dx,y-16,5.5,7,COFFEE,0.92)
    # tipped coral mug on its side, mouth toward viewer-left
    blob(812,812,150,104,CORAL_D,1,0.05,61)
    blob(800,798,148,102,CORAL,1,0.05,62)
    ellipse(742,800,92,102,(255,240,220))            # rim
    ellipse(742,800,74,86,(92,50,30))                # coffee inside
    ellipse(728,772,42,34,(140,84,44),0.8)
    arc(742,800,84,96,math.pi*0.55,math.pi*1.55,(255,252,244),10,0.9)
    # handle up in the air
    arc(896,742,66,58,math.pi*1.15,math.pi*2.25,CORAL,26)
    arc(896,742,66,58,math.pi*1.15,math.pi*2.25,CORAL_D,8,0.6)
    # cream stripe + painted sun on the mug body
    ellipse(856,838,27,27,(250,196,84))
    for i in range(8):
        t=i/8*2*math.pi
        line(856+math.cos(t)*34,838+math.sin(t)*34,856+math.cos(t)*46,838+math.sin(t)*46,(250,196,84),6)
    # glossy highlight + dripping lip
    bez((806,716),(872,706),(922,744),(934,796),(255,255,255),10,0.35)
    bez((690,852),(672,896),(690,922),(716,934),COFFEE,15,0.95)
    ellipse(716,940,13,10,COFFEE)
    # spoon flung aside + two beans
    line(930,884,996,842,(196,204,210),9); ellipse(922,890,24,14,(214,222,228),1,0.5)
    for (x,y) in [(646,866),(676,884)]:
        ellipse(x,y,15,10,(84,48,28),1,0.6); arc(x,y,11,6,0,math.pi,(40,22,14),3)
    # steam curls still rising: it JUST happened
    for x in (716,772):
        bez((x,690),(x-34,624),(x+36,576),(x-8,500),(255,250,240),8,0.55)

def finish():
    # hand grain + vignette
    for i in range(9000):
        x=rng.randrange(W); y=rng.randrange(H)
        px(x,y,(255,246,226) if rng.random()<0.5 else (20,30,34),0.05)
    pass

def save_png(path):
    raw=bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            sr=sg=sb=0
            for dy in (0,1):
                base=((y*2+dy)*W+x*2)*3
                sr+=buf[base]+buf[base+3]; sg+=buf[base+1]+buf[base+4]; sb+=buf[base+2]+buf[base+5]
            raw += bytes((sr//4,sg//4,sb//4))
    def chunk(tag,data):
        c=struct.pack(">I",len(data))+tag+data
        return c+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",1024,1024,8,2,0,0,0))
    png+=chunk(b"IDAT",zlib.compress(bytes(raw),9))+chunk(b"IEND",b"")
    with open(path,"wb") as f: f.write(png)
    return len(png)

def main():
    background(); table(); cat(); mug_and_spill(); finish()
    out=os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUT_DIR") or "/output"
    os.makedirs(out,exist_ok=True)
    n=save_png(os.path.join(out,"entry.png"))
    print(f"entry.png 1024x1024 {n} bytes -> {out}")

if __name__=="__main__":
    main()
