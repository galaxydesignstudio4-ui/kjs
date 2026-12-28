import os, random
from PIL import Image, ImageDraw
os.makedirs("static/demo", exist_ok=True)
B,Y,C,W,G,S=(18,55,125),(255,199,44),(255,247,227),(255,255,255),(96,160,90),(196,221,255)
SKIN=[(120,72,45),(150,95,60),(92,56,38)]
def child(d,x,y,k):
    c=SKIN[k%3]; d.rounded_rectangle((x-45,y,x+45,y+150),30,fill=W if k%2 else Y)
    d.polygon([(x-9,y),(x+9,y),(x,y+80)],fill=B); d.ellipse((x-38,y-82,x+38,y+4),fill=c)
    d.chord((x-40,y-88,x+40,y-20),180,360,fill=(30,22,20))
    for e in (-14,14): d.ellipse((x+e-4,y-44,x+e+4,y-36),fill=(20,12,10))
    d.arc((x-16,y-40,x+16,y-14),20,160,fill=W,width=4)
def scene(name,kind):
    im=Image.new("RGB",(1200,700),S); d=ImageDraw.Draw(im); d.rectangle((0,500,1200,700),fill=G)
    if kind in("class","lab","library","arts"):
        d.rectangle((0,0,1200,700),fill=C); d.rectangle((0,520,1200,700),fill=(214,170,120))
    if kind=="school":
        d.rectangle((150,190,1050,520),fill=W); d.rectangle((130,160,1070,200),fill=B); d.polygon([(470,160),(600,70),(730,160)],fill=Y)
        for x in range(190,1000,110):
            for y in (240,360): d.rectangle((x,y,x+70,y+75),fill=B)
        d.rectangle((560,400,640,520),fill=Y)
    elif kind=="class":
        d.rectangle((250,60,950,330),fill=(35,90,70)); d.text((300,100),"A B C   1 2 3",fill=W,font_size=80)
    elif kind=="lab":
        for x in (220,520,820): d.polygon([(x+50,150),(x+110,150),(x+110,250),(x+180,400),(x-20,400),(x+50,250)],fill=W,outline=B,width=6); d.polygon([(x+22,310),(x+138,310),(x+180,400),(x-20,400)],fill=Y)
    elif kind=="library":
        random.seed(3)
        for row in (60,230):
            x=60
            while x<1130:
                w=random.randint(30,60); d.rectangle((x,row+random.randint(0,40),x+w,row+140),fill=random.choice([B,Y,G,(200,80,60)])); x+=w+6
            d.rectangle((40,row+140,1160,row+158),fill=(130,90,55))
    elif kind=="sport":
        d.ellipse((880,80,1020,220),fill=Y); d.rectangle((420,260,780,500),outline=W,width=14); d.ellipse((950,520,1070,640),fill=W,outline=B,width=10)
    elif kind=="arts":
        for i,x in enumerate((180,420,660,900)): d.ellipse((x,200,x+70,255),fill=(B,Y,G,B)[i]); d.rectangle((x+58,80,x+70,230),fill=(B,Y,G,B)[i])
    xs={"school":(330,500,700,870),"sport":(200,380,780),"class":(260,600,940),"arts":(300,600,900)}.get(kind,(420,780))
    for k,x in enumerate(xs): child(d,x,500,k)
    im.save(f"static/demo/{name}.jpg",quality=85)
for n in ["school","class","lab","library","sport","arts"]: scene(n,n)
