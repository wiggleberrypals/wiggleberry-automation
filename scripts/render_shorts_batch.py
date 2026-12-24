import json, subprocess, wave, math, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

W,H=720,1280
ROOT=Path(".")
OUT=Path("output")
FF=imageio_ffmpeg.get_ffmpeg_exe()
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(size,bold=True):
    return ImageFont.truetype(FONT if bold else REG,size)

def center(draw,xy,text,f,fill,stroke_width=0,stroke_fill="#ffffff"):
    draw.text(xy,text,font=f,fill=fill,anchor="mm",align="center",stroke_width=stroke_width,stroke_fill=stroke_fill)

def bunny(d, cx=555, cy=930, scale=1.0):
    # Bibi: soft lavender bunny with upright ears and yellow bow tie.
    def box(v): return tuple(int(x*scale) for x in v)
    d.ellipse((cx-72*scale,cy-175*scale,cx-18*scale,cy+5*scale),fill="#f5eaff",outline="#bca5d7",width=max(2,int(4*scale)))
    d.ellipse((cx+18*scale,cy-175*scale,cx+72*scale,cy+5*scale),fill="#f5eaff",outline="#bca5d7",width=max(2,int(4*scale)))
    d.ellipse((cx-55*scale,cy-155*scale,cx-30*scale,cy-15*scale),fill="#e8c9dc")
    d.ellipse((cx+30*scale,cy-155*scale,cx+55*scale,cy-15*scale),fill="#e8c9dc")
    d.ellipse((cx-105*scale,cy-75*scale,cx+105*scale,cy+145*scale),fill="#f8f1ff",outline="#bca5d7",width=max(2,int(4*scale)))
    d.ellipse((cx-60*scale,cy-5*scale,cx-40*scale,cy+15*scale),fill="#d88da9")
    d.ellipse((cx+40*scale,cy-5*scale,cx+60*scale,cy+15*scale),fill="#d88da9")
    d.ellipse((cx-42*scale,cy-32*scale,cx-22*scale,cy-10*scale),fill="#473c59")
    d.ellipse((cx+22*scale,cy-32*scale,cx+42*scale,cy-10*scale),fill="#473c59")
    d.ellipse((cx-12*scale,cy-4*scale,cx+12*scale,cy+14*scale),fill="#d889a4")
    d.arc((cx-28*scale,cy+4*scale,cx+28*scale,cy+45*scale),5,175,fill="#70516f",width=max(2,int(4*scale)))
    # lavender overalls and yellow bow tie
    d.rounded_rectangle((cx-62*scale,cy+70*scale,cx+62*scale,cy+180*scale),radius=int(22*scale),fill="#9a79c6",outline="#76569f",width=max(2,int(4*scale)))
    d.ellipse((cx-13*scale,cy+95*scale,cx+13*scale,cy+121*scale),fill="#f6d65b")
    d.polygon([(cx-10*scale,cy+58*scale),(cx-48*scale,cy+35*scale),(cx-45*scale,cy+78*scale)],fill="#f5cf49")
    d.polygon([(cx+10*scale,cy+58*scale),(cx+48*scale,cy+35*scale),(cx+45*scale,cy+78*scale)],fill="#f5cf49")
    d.ellipse((cx-10*scale,cy+48*scale,cx+10*scale,cy+68*scale),fill="#ffe37b")

def background(im, accent):
    d=ImageDraw.Draw(im)
    # Layered pastel sky, rolling hills and a winding garden path.
    for y in range(0,850,10):
        t=y/850
        c=(int(201-18*t),int(237-12*t),int(255-4*t))
        d.rectangle((0,y,W,y+10),fill=c)
    d.ellipse((-150,590,430,1050),fill="#b9e7a8")
    d.ellipse((260,570,900,1080),fill="#a5dc98")
    d.rectangle((0,900,W,H),fill="#8bc978")
    d.polygon([(270,1280),(390,1280),(500,900),(330,900)],fill="#c8ad83")
    # Distant white fence adds depth to the garden setting.
    d.line((0,800,W,800),fill="#fff7e8",width=10)
    for x in range(20,W,82):
        d.rectangle((x,755,x+12,850),fill="#fff7e8")
        d.polygon([(x-4,755),(x+6,735),(x+16,755)],fill="#fff7e8")
    # Puffy clouds and a warm sun.
    d.ellipse((560,90,670,200),fill="#ffe58a")
    for x,y in [(95,180),(330,120),(540,260)]:
        d.ellipse((x-70,y-25,x+10,y+35),fill="#ffffff")
        d.ellipse((x-35,y-60,x+55,y+40),fill="#ffffff")
        d.ellipse((x+5,y-20,x+75,y+35),fill="#ffffff")
    # Foreground flower beds and leafy bushes.
    for x,y,c in [(55,1040,"#f6c8df"),(180,1150,"#fff0a7"),(660,1080,"#e6d2ff"),(610,1210,"#ffd1a8")]:
        d.line((x,y+18,x-5,y+105),fill="#398a54",width=8)
        for a in range(5):
            import math
            import math as _m
            ang=a*2*_m.pi/5
            px=x+int(20*_m.cos(ang)); py=y+int(20*_m.sin(ang))
            d.ellipse((px-13,py-13,px+13,py+13),fill=c)
        d.ellipse((x-10,y-10,x+10,y+10),fill="#ffd85c")
    for x,y in [(35,940),(690,950),(260,1010),(500,1170)]:
        d.ellipse((x-35,y-25,x+35,y+25),fill="#76bd70")
        d.ellipse((x-20,y-35,x+20,y+20),fill="#8bd17e")
    d.rounded_rectangle((26,34,694,230),radius=38,fill="#fffaf0",outline=accent,width=8)
    return d

def draw_object(d, shape, color):
    cx,cy=360,670
    if shape=="apple":
        d.ellipse((cx-125,cy-130,cx+125,cy+135),fill=color,outline="#ffffff",width=8)
        d.line((cx,cy-120,cx+18,cy-190),fill="#79543a",width=18)
        d.ellipse((cx+10,cy-190,cx+100,cy-145),fill="#55a96a")
    elif shape in ("ball","balloon"):
        d.ellipse((cx-135,cy-135,cx+135,cy+135),fill=color,outline="#ffffff",width=8)
        d.arc((cx-105,cy-100,cx+105,cy+110),210,330,fill="#ffffff",width=13)
        if shape=="balloon":
            d.polygon([(cx-18,cy+128),(cx+18,cy+128),(cx,cy+155)],fill=color)
            d.line((cx,cy+155,cx-10,cy+290),fill="#6d6d6d",width=4)
    elif shape=="sun":
        for a in range(0,360,45):
            x1=cx+int(150*math.cos(math.radians(a))); y1=cy+int(150*math.sin(math.radians(a)))
            x2=cx+int(215*math.cos(math.radians(a))); y2=cy+int(215*math.sin(math.radians(a)))
            d.line((x1,y1,x2,y2),fill=color,width=24)
        d.ellipse((cx-140,cy-140,cx+140,cy+140),fill=color)
    elif shape=="banana":
        d.arc((cx-190,cy-180,cx+190,cy+210),205,335,fill=color,width=95)
    elif shape=="leaf":
        d.ellipse((cx-160,cy-105,cx+160,cy+105),fill=color,outline="#ffffff",width=7)
        d.line((cx-145,cy+90,cx+145,cy-90),fill="#286b42",width=12)
    elif shape=="frog":
        d.ellipse((cx-155,cy-80,cx+155,cy+165),fill=color,outline="#ffffff",width=7)
        for x in (cx-85,cx+85):
            d.ellipse((x-48,cy-130,x+48,cy-35),fill=color,outline="#ffffff",width=5)
            d.ellipse((x-18,cy-105,x+18,cy-65),fill="#ffffff")
            d.ellipse((x-8,cy-98,x+8,cy-78),fill="#333333")
        d.arc((cx-75,cy+15,cx+75,cy+105),5,175,fill="#28513a",width=9)
    elif shape=="grape":
        for x,y in [(cx,cy-100),(cx-80,cy-20),(cx+80,cy-20),(cx-120,cy+65),(cx,cy+65),(cx+120,cy+65),(cx,cy+155)]:
            d.ellipse((x-65,y-65,x+65,y+65),fill=color,outline="#ffffff",width=5)
        d.polygon([(cx-5,cy-170),(cx+65,cy-220),(cx+110,cy-170)],fill="#55a96a")
    elif shape=="flower":
        for a in range(0,360,72):
            x=cx+int(90*math.cos(math.radians(a))); y=cy+int(90*math.sin(math.radians(a)))
            d.ellipse((x-62,y-62,x+62,y+62),fill=color,outline="#ffffff",width=5)
        d.ellipse((cx-55,cy-55,cx+55,cy+55),fill="#ffd85c")
        d.line((cx,cy+140,cx,cy+310),fill="#34864e",width=18)
    else:
        d.ellipse((cx-120,cy-120,cx+120,cy+120),fill=color,outline="#ffffff",width=8)

def render_scene(e,s,index,total,work):
    wav=work/f"{index}.wav"; png=work/f"{index}.png"; mp4=work/f"{index}.mp4"
    subprocess.run(["python","-m","piper","-m","voice.onnx","-f",str(wav)],input=s["speech"],text=True,check=True)
    with wave.open(str(wav)) as w: duration=w.getnframes()/w.getframerate()
    im=Image.new("RGB",(W,H),"#fff4df")
    d=background(im,e["color"])
    lines=[]; line=""
    for word in s["text"].split():
        trial=(line+" "+word).strip()
        if d.textlength(trial,font=font(43))>590 and line:
            lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    for j,t in enumerate(lines):
        center(d,(360,105+j*54),t,font(43),"#3d3650")
    # Give each beat a different composition: Bibi alternates sides and reacts to the featured object.
    if s.get("shape"):
        # Soft halo and layered shadow give the featured object clearer separation.
        d.ellipse((175,455,545,835),fill="#fff9e8",outline="#ffffff",width=8)
        d.ellipse((215,755,505,805),fill="#78a96f")
        draw_object(d,s["shape"],s.get("object_color",e["color"]))
    bx = 560 if index % 2 == 0 else 160
    by = 930 if index % 3 else 900
    bunny(d,bx,by,0.78)
    # Add playful, color-matched garden details that change from beat to beat.
    for k in range(3):
        sx = 90 + ((index * 113 + k * 197) % 540)
        sy = 430 + ((index * 71 + k * 89) % 330)
        r = 10 + ((index + k) % 3) * 4
        d.ellipse((sx-r,sy-r,sx+r,sy+r),fill="#fff7c7",outline="#ffffff",width=3)
    # A clear, child-friendly learning prompt anchors each scene.
    d.rounded_rectangle((85,850,635,915),radius=28,fill="#fffaf0",outline=e["color"],width=5)
    prompt = s.get("prompt") or ("Can you say it?" if index % 2 == 0 else "Look, learn, and say it!")
    center(d,(360,883),prompt,font(28),"#4a4050")
    # Consistent branded footer and safe-area framing.
    d.rounded_rectangle((18,18,702,1262),radius=30,outline="#fffaf0",width=5)
    center(d,(360,1208),"WIGGLEBERRY PALS",font(27),"#4a4050")
    im.save(png)
    # Gentle push-in across each scene; no abrupt cuts or static frame hold.
    vf="scale=780:1386,crop=720:1280,zoompan=z='min(zoom+0.00055,1.04)':x='iw/2-(iw/zoom/2)+sin(on/19)*13':y='ih/2-(ih/zoom/2)+cos(on/23)*9':d=1:s=720x1280:fps=25,format=yuv420p"
    subprocess.run([FF,"-loglevel","error","-y","-loop","1","-i",str(png),"-i",str(wav),"-t",str(duration+0.7),"-vf",vf,"-r","25","-c:v","libx264","-preset","veryfast","-crf","22","-c:a","aac","-b:a","96k","-af","apad","-shortest",str(mp4)],check=True)
    return mp4

def main():
    episodes=json.loads(Path("content/shorts-batch.json").read_text())
    assert len(episodes)==5 and len({e["id"] for e in episodes})==5
    OUT.mkdir(exist_ok=True)
    for e in episodes:
        assert re.fullmatch(r"[a-z0-9-]+",e["id"])
        assert len(e["scenes"])>=5
        work=OUT/e["id"]; work.mkdir(exist_ok=True)
        clips=[render_scene(e,s,i,len(e["scenes"]),work) for i,s in enumerate(e["scenes"])]
        listing=work/"concat.txt"
        listing.write_text("".join("file '"+p.name+"'\n" for p in clips))
        subprocess.run([FF,"-loglevel","error","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(OUT/(e["id"]+".mp4"))],check=True)
    print("Rendered five character-led color Shorts.")

if __name__=="__main__":
    main()
