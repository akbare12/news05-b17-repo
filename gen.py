#!/usr/bin/env python3
"""Render the 5 December 2026 world-news sheet (1024x1024) to entry.png."""
from PIL import Image, ImageDraw, ImageFont
import math, os

W = H = 1024
CREAM=(244,236,216); INK=(24,26,34); NAVY=(13,24,48); RED=(178,24,32)
TEAL=(11,94,89); GOLD=(217,164,65); PAPER=(252,249,240); GREY=(96,98,104)
SERIF="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def F(p,s): return ImageFont.truetype(p,s)
img=Image.new("RGB",(W,H),CREAM); d=ImageDraw.Draw(img)

def wrap(text,font,maxw):
    words,lines,cur=text.split(),[],""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=maxw or not cur: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def text(x,y,s,font,fill=INK,lh=None,maxw=None):
    lines=wrap(s,font,maxw) if maxw else [s]
    for i,ln in enumerate(lines): d.text((x,y+i*(lh or font.size+3)),ln,font=font,fill=fill)
    return y+len(lines)*(lh or font.size+3)
def pill(x,y,s,bg):
    f=F(BOLD,10); w=d.textlength(s,font=f)+14
    d.rounded_rectangle([x,y,x+w,y+17],8,fill=bg); d.text((x+7,y+3),s,font=f,fill=(255,255,255))
    return x+w+6
def numbadge(x,y,n,bg=RED):
    d.ellipse([x,y,x+30,y+30],fill=bg); f=F(BOLD,16)
    d.text((x+15-d.textlength(str(n),font=f)/2,y+5),str(n),font=f,fill=(255,255,255))

# ---- masthead + ticker ----
d.rectangle([0,0,W,96],fill=NAVY); d.rectangle([0,96,W,122],fill=RED)
text(22,8,"SATURDAY",F(BOLD,15),GOLD)
text(20,26,"5 December 2026",F(SERIF,52),(255,255,255))
text(690,16,"THE WORLD IN",F(BOLD,17),(255,255,255))
text(690,40,"ONE PAGE",F(SERIF,34),GOLD)
text(690,76,"30 stories  •  13 pictured",F(SANS,13),(210,218,235))
text(20,101,"LIVE WIRE  •  GAMBIA VOTES  •  KYIV BARRAGE  •  HORMUZ JET DOWN  •  BITCOIN UNDER $50K  •  REKO DIQ HOSTAGES",F(BOLD,13),(255,255,255))

# ---- KPI strip (7 figures, shuffled order for this edition) ----
kpis=[("123","drones over\nKyiv/Kaniv"),("1.15M","Gambia\nvoters"),("26","dead, Fujian\ntunnel fire"),
      ("1961","last US military\nexecution"),("4","killed in\nKyiv/Kaniv"),("3rd","night: Riyadh\nmissile downed"),
      ("5 + ~30","Reko Diq dead\n+ hostages")]
for i,(big,small) in enumerate(kpis):
    x=14+i*143; bg=PAPER if i%2==0 else (232,222,196)
    d.rounded_rectangle([x,128,x+134,190],8,fill=bg,outline=(190,178,150))
    text(x+10,131,big,F(SERIF,25),RED if i%3==0 else NAVY)
    text(x+10,161,small,F(SANS,10),GREY,lh=12)

# ---- simple scene pictograms ----
def scene(kind,x,y,w,h):
    global d
    main_d=d; tmp=Image.new("RGB",(W,H),CREAM); d=ImageDraw.Draw(tmp)
    sky={"ballot":(250,224,160),"kyiv":(38,44,74),"hood":(214,196,168)}.get(kind,(168,205,226))
    d.rectangle([x,y,x+w,y+h],fill=sky)
    cx,cy=x+w//2,y+h//2
    if kind=="ballot":
        d.rectangle([cx-52,cy-14,cx+52,cy+26],fill=(120,74,32)); d.rectangle([cx-58,cy-24,cx+58,cy-12],fill=(90,54,22))
        d.rectangle([cx-30,cy-52,cx+30,cy-22],fill=(255,255,255),outline=INK)
        for i,c in enumerate([RED,TEAL,GOLD,NAVY,(120,60,160)]):
            d.ellipse([cx-70+i*32,cy+30,cx-52+i*32,cy+48],fill=c,outline=(255,255,255))
    elif kind=="kyiv":
        for i,bh in enumerate([46,70,38,62,50,74,42]):
            bx=x+14+i*(w-28)//7; d.rectangle([bx,y+h-bh,bx+34,y+h],fill=(16,18,30))
            for wy in range(y+h-bh+8,y+h-8,14): d.rectangle([bx+6,wy,bx+12,wy+6],fill=GOLD)
        for i in range(5):
            px,py=x+36+i*58,y+22+(i%2)*20
            d.line([px,py,px+26,py+16],fill=(255,150,60),width=3); d.ellipse([px+24,py+13,px+34,py+23],fill=(255,190,80))
    elif kind=="hood":
        d.ellipse([cx-38,cy-46,cx+38,cy+30],fill=(255,252,244),outline=INK,width=4)
        d.line([cx,cy-8,cx,cy-34],fill=INK,width=5); d.line([cx,cy-8,cx+20,cy+2],fill=RED,width=5)
        d.rectangle([cx-52,cy+34,cx+52,cy+48],fill=(90,54,22))
        text(cx-26,cy+35,"1pm CST",F(BOLD,11),(255,255,255))
    elif kind in ("jet","missile"):
        d.polygon([(x+18,cy+18),(cx+30,cy-26),(cx+58,cy-30),(cx+34,cy+2),(x+w-16,cy+26),(cx+6,cy+22)],fill=(70,80,96))
        d.polygon([(cx-6,cy+4),(cx-34,cy+34),(cx+16,cy+20)],fill=(50,58,72))
        d.line([x+14,cy+34,cx-10,cy+16],fill=(255,255,255),width=4)
    elif kind=="fire":
        for i in range(6):
            fx=x+22+i*(w-44)//6
            d.polygon([(fx,y+h-4),(fx+14,y+6+(i%3)*7),(fx+28,y+h-4)],fill=(232,92,28) if i%2 else (246,166,40))
        d.rectangle([x+14,y+h-16,x+w-14,y+h-5],fill=(52,52,58))
    elif kind=="mine":
        d.polygon([(x+10,y+h),(cx,y+14),(x+w-10,y+h)],fill=(128,96,64))
        d.polygon([(cx-26,y+h),(cx,cy),(cx+26,y+h)],fill=(30,24,18))
        d.line([cx,y+14,cx,cy-6],fill=INK,width=3); d.ellipse([cx-7,cy-14,cx+7,cy],fill=GOLD)
    elif kind=="coin":
        r=min(38,h//2-3); d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=GOLD,outline=(160,110,20),width=4)
        text(cx-9,cy-17,"B",F(SERIF,32),(120,80,10))
        d.line([x+14,y+16,cx+8,cy+22],fill=RED,width=4); d.polygon([(cx+8,cy+30),(cx-4,cy+12),(cx+20,cy+14)],fill=RED)
    elif kind=="power":
        d.polygon([(cx+8,y+12),(cx-26,cy+8),(cx-2,cy+8),(cx-14,y+h-12),(cx+30,cy-8),(cx+4,cy-8)],fill=GOLD,outline=(150,100,10))
        d.line([x+16,y+14,x+w-16,y+h-14],fill=RED,width=5)
    elif kind=="tanker":
        d.rectangle([x+14,cy+16,x+w-14,cy+38],fill=(44,52,66)); d.rectangle([cx-8,cy-16,cx+34,cy+16],fill=(200,70,50))
        for i in range(4): d.arc([x+10+i*38,cy+34,x+48+i*38,cy+56],0,180,fill=(30,90,140),width=3)
    elif kind=="forum":
        d.rectangle([x+20,cy+30,x+w-20,cy+42],fill=(90,74,52))
        for i in range(4): d.rectangle([x+30+i*(w-70)//4,y+18,x+42+i*(w-70)//4,cy+30],fill=(240,234,216))
        d.polygon([(x+12,y+20),(cx,y+2),(x+w-12,y+20)],fill=TEAL)
    elif kind=="blast":
        for a in range(0,360,30):
            r1,r2=10,min(44,h//2-2); d.line([cx+math.cos(math.radians(a))*r1,cy+math.sin(math.radians(a))*r1,
                                 cx+math.cos(math.radians(a))*r2,cy+math.sin(math.radians(a))*r2],fill=(232,92,28),width=5)
        d.ellipse([cx-18,cy-18,cx+18,cy+18],fill=(246,190,60))
    elif kind=="dam":
        d.rectangle([x+16,y+16,x+w-16,cy+6],fill=(70,140,190))
        d.polygon([(x+16,cy+6),(x+w-16,cy+6),(x+w-40,y+h-8),(x+40,y+h-8)],fill=(150,150,152))
        for i in range(3): d.line([cx-30+i*30,cy+10,cx-36+i*30,y+h-12],fill=(240,248,255),width=4)
    img.paste(tmp.crop((x,y,x+w,y+h)),(x,y)); d=main_d
    d.rectangle([x,y,x+w,y+h],outline=(170,160,140))

heroes=[
 (1,"ballot","GAMBIA • ELECTION","Barrow seeks a 3rd term as 1.15M vote",
  "Marbles, 7 candidates: can incumbency be beaten at the ballot box?","CONFIRMED",TEAL),
 (2,"kyiv","UKRAINE • WAR","Russian barrage hits Kyiv + Kaniv overnight",
  "123 drones, 25 cruise missiles; 4 killed. Grids and a dam under fire.","CONFIRMED",TEAL),
 (3,"hood","USA • MILITARY JUSTICE","Fort Hood: Hasan firing squad set for 1pm CST",
  "First US military execution since 1961. Scheduled, not yet carried out.","CONFIRMED",TEAL),
]
for i,(n,kind,kick,head,why,status,sc) in enumerate(heroes):
    x=14+i*337; y=198
    d.rounded_rectangle([x,y,x+323,y+236],10,fill=PAPER,outline=(190,178,150))
    scene(kind,x+8,y+8,307,100); numbadge(x+14,y+14,n)
    text(x+12,y+114,kick,F(BOLD,11),RED)
    yy=text(x+12,y+130,head,F(SERIF,19),INK,lh=21,maxw=300)
    yy=text(x+12,yy+2,why,F(SANS,12),GREY,lh=14,maxw=300)
    pill(x+12,y+210,status,sc); text(x+120,y+212,"WHY IT MATTERS ↑",F(BOLD,10),TEAL)

# ---- world map with numbered pins (left) ----
mx,my,mw,mh=14,446,352,216
d.rounded_rectangle([mx,my,mx+mw,my+mh],10,fill=(196,220,232),outline=(150,170,180))
text(mx+12,my+8,"WHERE IT HAPPENED",F(BOLD,12),NAVY)
land=[[(30,70),(95,52),(130,78),(112,118),(78,112),(58,140),(38,112)],          # N America
      [(86,146),(116,140),(128,176),(104,208),(88,182)],                          # S America
      [(168,58),(206,48),(214,74),(192,86),(170,80)],                             # Europe
      [(172,92),(218,88),(232,128),(206,172),(184,140)],                          # Africa
      [(216,52),(312,44),(330,84),(292,104),(252,92),(224,78)],                   # Asia
      [(286,150),(330,146),(336,178),(298,184)]]                                  # Oceania
for poly in land: d.polygon([(mx+px,my+py) for px,py in poly],fill=(148,178,128),outline=(110,140,96))
pins=[(1,188,118),(2,206,66),(3,74,86),(4,248,96),(5,238,104),(6,296,92),(7,262,86),
      (8,96,70),(9,200,60),(10,244,112),(11,232,98),(12,252,58),(13,212,72)]
for n,px,py in pins:
    d.ellipse([mx+px-10,my+py-10,mx+px+10,my+py+10],fill=RED,outline=(255,255,255),width=2)
    f=F(BOLD,10); d.text((mx+px-d.textlength(str(n),font=f)/2,my+py-6),str(n),font=f,fill=(255,255,255))
text(mx+12,my+mh-24,"Pins match story numbers 1–13",F(SANS,11),NAVY)

# ---- ten pictured cards 4-13 (right of map, 5 x 2) ----
cards=[
 (4,"jet","HORMUZ • AIR","US F-16 down off Oman; pilot rescued","CLAIM",RED),
 (5,"missile","SAUDI • DEFENCE","Houthi missile downed over Riyadh","REPORTED",(176,116,20)),
 (6,"fire","CHINA • DISASTER","Fujian tunnel truck fire kills 26","CONFIRMED",TEAL),
 (7,"mine","PAKISTAN • ATTACK","Reko Diq attack: 5 killed, hostages","REPORTED",(176,116,20)),
 (8,"coin","MARKETS • CRYPTO","Bitcoin under $50k, ~$41–45k range","REPORTED",(176,116,20)),
 (9,"power","UKRAINE • ENERGY","All-day power cuts after grid strikes","CONFIRMED",TEAL),
 (10,"tanker","UAE • SHIPPING","Tankers hit / ablaze off Fujairah","REPORTED",(176,116,20)),
 (11,"forum","QATAR • DIPLOMACY","Doha Forum opens; Araghchi attends","REPORTED",(176,116,20)),
 (12,"blast","RUSSIA • BLAST","Sarov explosion: 5 dead, radiation OK","REPORTED",(176,116,20)),
 (13,"dam","UKRAINE • KANIV","Kaniv dam hit, traffic closed","CLAIM",RED),
]
for i,(n,kind,kick,head,status,sc) in enumerate(cards):
    x=376+(i%5)*128; y=446+(i//5)*110
    d.rounded_rectangle([x,y,x+122,y+104],8,fill=PAPER,outline=(190,178,150))
    scene(kind,x+5,y+5,112,44); numbadge(x+8,y+8,n)
    text(x+7,y+52,kick,F(BOLD,8),RED)
    yy=text(x+7,y+63,head,F(BOLD,9),INK,lh=10,maxw=110)
    pill(x+7,y+86,status,sc)

# ---- ALSO: stories 14-30, two columns, dark panel (geometry variant) ----
also=[
 (14,"SAUDI","Farasan pier hit, limited damage","REPORTED"),
 (15,"GAMBIA","Voting by marbles; 7 candidates on the ballot","CONFIRMED"),
 (16,"PAKISTAN","Reko Diq: 950+ secured; ~24–30 hostages","REPORTED"),
 (17,"USA","Waltz named White House press secretary","REPORTED"),
 (18,"LEBANON","Hezbollah's Qassem launches protest campaign","REPORTED"),
 (19,"CYBER","China-linked hackers: Artex claim; Beijing denies","CLAIM"),
 (20,"HORMUZ","Jet cause disputed: friendly-fire vs SAM","CLAIM"),
 (21,"MARKETS","Quantum/AI encryption fears in BTC slide","REPORTED"),
 (22,"UKRAINE","Grid strikes drive the all-day blackouts","CONFIRMED"),
 (23,"QATAR","Doha: Iran–US stalemate on the agenda","REPORTED"),
 (24,"RUSSIA","Sarov blast reported 4–5 Dec; treat timing with care","REPORTED"),
 (25,"USA","Hasan case: 13 killed at Fort Hood in 2009","CONFIRMED"),
 (26,"OMAN","F-16 pilot ejected, pulled out by drone boat","REPORTED"),
 (27,"GAMBIA","1.15M voters decide Barrow's 3rd term","CONFIRMED"),
 (28,"KYIV","25 cruise missiles in the overnight barrage","CONFIRMED"),
 (29,"UAE","Fujairah tanker fires raise Hormuz shipping risk","REPORTED"),
 (30,"RIYADH","Third straight night of missile interceptions","REPORTED"),
]
d.rounded_rectangle([14,674,1010,918],10,fill=NAVY)
text(28,684,"ALSO ON THE DAY",F(SERIF,20),GOLD)
text(760,688,"numbered • status-labelled",F(SANS,12),(200,210,228))
for i,(n,kick,head,status) in enumerate(also):
    x=28+(i//9)*492; y=716+(i%9)*22
    f=F(BOLD,13); d.ellipse([x,y,x+20,y+20],fill=RED)
    d.text((x+10-d.textlength(str(n),font=F(BOLD,10))/2,y+4),str(n),font=F(BOLD,10),fill=(255,255,255))
    text(x+27,y+2,kick,F(BOLD,11),GOLD)
    text(x+27+d.textlength(kick+"  ",font=F(BOLD,11)),y+1,head,F(SANS,12),(245,246,250))
    text(x+398,y+3,status,F(BOLD,8),(160,220,200) if status=="CONFIRMED" else (240,200,140))

# ---- DATE CHECK (2 lines) + footer legend ----
d.rounded_rectangle([14,928,1010,982],8,fill=(255,243,205),outline=GOLD)
text(28,934,"DATE CHECK:",F(BOLD,13),RED)
text(128,934,"Bolton 6 months, US jobs −6,000 (Nov) and Tunisia migrants 23 dead are 4 Dec finals — kept out of today's leads.",F(SANS,12),INK,maxw=860,lh=15)
text(128,958,"Hormuz jet cause and Kaniv dam hit are CLAIMs, not settled fact. Sarov timing reported across 4–5 Dec.",F(SANS,12),INK)
text(14,992,"Sources: wire + aggregator reports cross-checked against the day's consensus; status pill on every story.",F(SANS,11),GREY)
text(14,1007,"CONFIRMED = settled  •  REPORTED = single-thread reporting  •  CLAIM = disputed  •  Saturday 5 December 2026",F(BOLD,11),NAVY)

out=os.path.join(os.path.dirname(os.path.abspath(__file__)),"entry.png")
img.save(out,optimize=True)
print(out,os.path.getsize(out))
