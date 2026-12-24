import json, subprocess, wave, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
chapters = json.loads((ROOT / "content/longform-002-narration.json").read_text())["chapters"]
assert len(chapters) == 7, "Expected intro, five counting scenes and ending"

def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + name, size)

TITLE, LABEL, NUMBER, BRAND = font(43, True), font(29, True), font(38, True), font(25, True)
BG = "#fff7e8"
INK = "#294535"

def scene(i, title):
    im = Image.new("RGB", (1280, 720), BG)
    d = ImageDraw.Draw(im)
    # soft sky, rolling garden and a sun/cloud backdrop
    d.ellipse((1030, 175, 1165, 310), fill="#ffd76a")
    for cx, cy in [(175,245),(1040,360),(500,330)]:
        d.ellipse((cx-65,cy-22,cx+5,cy+35), fill="#ffffff")
        d.ellipse((cx-25,cy-48,cx+55,cy+35), fill="#ffffff")
        d.ellipse((cx+20,cy-18,cx+90,cy+35), fill="#ffffff")
    d.rectangle((0,535,1280,720), fill="#a8d98c")
    d.ellipse((-160,485,700,650), fill="#bde5a0")
    d.ellipse((520,490,1430,660), fill="#9fd184")
    # header card
    d.rounded_rectangle((48,38,1232,132), radius=28, fill="#ffffff", outline="#e9dfc9", width=3)
    d.text((640,85), title, font=TITLE, fill=INK, anchor="mm")
    # tiny flowers in the foreground
    for x,y,col in [(90,610,"#ed8db0"),(1180,600,"#f4c64e"),(230,665,"#ffffff"),(1040,665,"#ed8db0")]:
        for a in range(5):
            ang=a*math.tau/5
            px=x+18*math.cos(ang); py=y+18*math.sin(ang)
            d.ellipse((px-10,py-10,px+10,py+10),fill=col)
        d.ellipse((x-8,y-8,x+8,y+8),fill="#f6c84c")
    d.text((640,690),"WIGGLEBERRY PALS",font=BRAND,fill=INK,anchor="mm")
    return im

def animal(d, kind, x, y, s=1.0):
    def box(a,b,c,e): return (int(x+a*s),int(y+b*s),int(x+c*s),int(y+e*s))
    def line(points, fill=INK, width=5):
        d.line([(int(x+a*s),int(y+b*s)) for a,b in points],fill=fill,width=max(2,int(width*s)),joint="curve")
    if kind == "Snail":
        d.ellipse(box(-48,-30,25,42),fill="#f5c66b",outline=INK,width=4)
        d.arc(box(-34,-55,30,15),0,330,fill="#9a633d",width=max(4,int(9*s)))
        d.ellipse(box(-8,-44,35,-5),fill="#d98e55",outline=INK,width=3)
        line([(-30,35),(42,35)],"#d98e55",8)
        line([(18,-28),(28,-52),(38,-52)],INK,4)
        d.ellipse(box(33,-58,42,-49),fill=INK)
        d.ellipse(box(42,-58,51,-49),fill=INK)
    elif kind == "Butterfly":
        d.ellipse(box(-55,-42,-3,8),fill="#f5a0bd",outline=INK,width=3)
        d.ellipse(box(3,-42,55,8),fill="#f5a0bd",outline=INK,width=3)
        d.ellipse(box(-45,0,-3,42),fill="#9ed9ed",outline=INK,width=3)
        d.ellipse(box(3,0,45,42),fill="#9ed9ed",outline=INK,width=3)
        d.ellipse(box(-7,-34,7,34),fill="#594c42")
        line([(-3,-30),(-20,-48)],INK,3); line([(3,-30),(20,-48)],INK,3)
    elif kind == "Bee":
        d.ellipse(box(-42,-28,42,32),fill="#ffd34e",outline=INK,width=4)
        for xx in (-16,12): line([(xx,-22),(xx,25)],"#4d4a38",8)
        d.ellipse(box(-28,-54,-2,-25),fill="#d8f1ff",outline=INK,width=3)
        d.ellipse(box(5,-54,31,-25),fill="#d8f1ff",outline=INK,width=3)
        d.ellipse(box(20,-12,28,-4),fill=INK)
        line([(35,0),(50,8)],INK,3)
    elif kind == "Frog":
        d.ellipse(box(-42,-20,42,40),fill="#8ed16e",outline=INK,width=4)
        d.ellipse(box(-34,-45,-2,-12),fill="#8ed16e",outline=INK,width=4)
        d.ellipse(box(2,-45,34,-12),fill="#8ed16e",outline=INK,width=4)
        d.ellipse(box(-24,-37,-12,-23),fill="white"); d.ellipse(box(12,-37,24,-23),fill="white")
        d.ellipse(box(-20,-33,-14,-25),fill=INK); d.ellipse(box(14,-33,20,-25),fill=INK)
        d.arc(box(-15,-5,18,22),0,180,fill=INK,width=3)
    else: # Duck
        d.ellipse(box(-38,-12,35,42),fill="#ffdf65",outline=INK,width=4)
        d.ellipse(box(-8,-52,37,-15),fill="#ffdf65",outline=INK,width=4)
        d.polygon([ (int(x+25*s),int(y-37*s)),(int(x+52*s),int(y-28*s)),(int(x+25*s),int(y-20*s)) ],fill="#ee9650")
        d.ellipse(box(17,-42,24,-35),fill=INK)
        d.arc(box(-25,-2,20,30),190,340,fill="#d99d35",width=3)

def draw_bibi(d, x=1090, y=485, s=0.78):
    # Bibi: a consistent lavender bunny mascot with a yellow bow tie.
    def b(a,bb,c,e): return (int(x+a*s),int(y+bb*s),int(x+c*s),int(y+e*s))
    d.ellipse(b(-42,-112,-8,-28),fill="#a98be8",outline="#51416f",width=4)
    d.ellipse(b(8,-112,42,-28),fill="#a98be8",outline="#51416f",width=4)
    d.ellipse(b(-33,-99,-17,-43),fill="#f4b5cf")
    d.ellipse(b(17,-99,33,-43),fill="#f4b5cf")
    d.ellipse(b(-50,-20,50,78),fill="#b99bea",outline="#51416f",width=4)
    d.ellipse(b(-57,-72,57,34),fill="#c8aff4",outline="#51416f",width=4)
    d.ellipse(b(-40,-12,-19,7),fill="#f3a9c4")
    d.ellipse(b(19,-12,40,7),fill="#f3a9c4")
    d.ellipse(b(-27,-42,-15,-28),fill="#342b46")
    d.ellipse(b(15,-42,27,-28),fill="#342b46")
    d.ellipse(b(-5,-22,5,-12),fill="#e88eae")
    d.arc(b(-17,-23,17,8),5,175,fill="#51416f",width=3)
    d.polygon([(int(x-9*s),int(y+34*s)),(int(x-35*s),int(y+19*s)),(int(x-35*s),int(y+49*s))],fill="#ffd65a",outline="#51416f")
    d.polygon([(int(x+9*s),int(y+34*s)),(int(x+35*s),int(y+19*s)),(int(x+35*s),int(y+49*s))],fill="#ffd65a",outline="#51416f")
    d.ellipse(b(-8,26,8,42),fill="#f2bd42",outline="#51416f",width=2)

def draw_scene(i, title, phase=0.0):
    im=scene(i,title); d=ImageDraw.Draw(im)
    kinds=["Snail","Butterfly","Bee","Frog","Duck"]
    if 1 <= i <= 5:
        kind=kinds[i-1]; count=i
        d.rounded_rectangle((400,155,880,212),radius=22,fill="#fff0bd")
        d.text((640,183),f"Let's count {count} {kind.lower()}" + ("" if count==1 else "s"),font=LABEL,fill=INK,anchor="mm")
        gap=190 if count<=3 else 150
        start=640-(count-1)*gap/2
        for j in range(count):
            x=start+j*gap
            # subtle shadow and individual character illustration
            d.ellipse((x-66,492,x+66,512),fill="#83bd6f")
            animal(d,kind,x,365+int(7*math.sin(phase*math.tau)),1.22 if count>=4 else 1.35)
            d.rounded_rectangle((x-35,445,x+35,492),radius=15,fill="#ffffff",outline="#d9e6cc",width=2)
            d.text((x,469),str(j+1),font=NUMBER,fill=INK,anchor="mm")
    elif i == 0:
        d.text((640,330),"A little counting adventure!",font=font(45,True),fill=INK,anchor="mm")
        d.text((640,405),"Ready? Let's explore the garden.",font=LABEL,fill="#52734e",anchor="mm")
        animal(d,"Butterfly",470,500+int(8*math.sin(phase*math.tau)),0.8); animal(d,"Snail",800,500+int(5*math.sin(phase*math.tau)),0.8)
    else:
        d.text((640,330),"Wonderful counting!",font=font(48,True),fill=INK,anchor="mm")
        d.text((640,405),"You counted five garden friends.",font=LABEL,fill="#52734e",anchor="mm")
        animal(d,"Frog",470,500+int(6*math.sin(phase*math.tau)),0.8); animal(d,"Duck",800,500+int(6*math.sin(phase*math.tau)),0.8)
    draw_bibi(d, y=485+int(7*math.sin(phase*math.tau+1)))
    return im

clips=[]
for i, chapter in enumerate(chapters):
    wav=OUT/f"chapter-{i}.wav"; frames=OUT/f"chapter-{i}-frames"; mp4=OUT/f"chapter-{i}.mp4"
    frames.mkdir(exist_ok=True)
    subprocess.run(["python","-m","piper","-m","voice.onnx","-f",str(wav)],input=chapter["narration"],text=True,check=True)
    with wave.open(str(wav)) as w: duration=w.getnframes()/w.getframerate()
    # Render gentle looping character bobs at 8 fps; encode at 25 fps for smooth playback.
    frame_count=max(1,int((duration+4)*8))
    for frame in range(frame_count):
        draw_scene(i,chapter["title"],frame/8).save(frames/f"frame-{frame:05d}.png")
    subprocess.run([FF,"-loglevel","error","-y","-framerate","8","-i",str(frames/"frame-%05d.png"),"-i",str(wav),"-t",str(duration+4),"-vf","fps=25,format=yuv420p","-c:v","libx264","-preset","medium","-crf","20","-c:a","aac","-b:a","160k","-af","apad","-shortest",str(mp4)],check=True)
    clips.append(mp4)
listing=OUT/"concat.txt"
listing.write_text("".join("file '"+p.name+"'\n" for p in clips))
subprocess.run([FF,"-loglevel","error","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(OUT/"garden-counting.mp4")],check=True)
