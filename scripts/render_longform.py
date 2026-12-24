import json, subprocess, wave, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
chapters=json.loads(Path('content/longform-001-narration.json').read_text())['chapters']
assert len(chapters)==7
out=Path('output'); out.mkdir(exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',48)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',34)
colors=['#c83d50','#2878bc','#d5a800','#27864c','#8550ad','#b45e9b','#317c80']
clips=[]
for i,c in enumerate(chapters):
    wav=out/f'{i}.wav'; png=out/f'{i}.png'; mp4=out/f'{i}.mp4'
    subprocess.run(['python','-m','piper','-m','voice.onnx','-f',str(wav)],input=c['narration'],text=True,check=True)
    with wave.open(str(wav)) as w: duration=w.getnframes()/w.getframerate()
    im=Image.new('RGB',(1280,720),'#fff3db'); d=ImageDraw.Draw(im)
    d.rectangle((0,520,1280,720),fill='#b9df94')
    d.rounded_rectangle((70,55,1210,175),30,fill=colors[i])
    d.text((640,115),c['title'],font=font,fill='white',anchor='mm')
    # Draw objects named in each chapter instead of repeating the same flowers.
    if i in (0, 1, 3, 6):
        for j in range(3):
            x=280+j*350
            d.line((x,460,x,550),fill='#39844a',width=12)
            for dx,dy in [(0,-50),(-45,0),(45,0),(0,45)]:
                d.ellipse((x+dx-32,420+dy-32,x+dx+32,420+dy+32),fill=colors[i])
            d.ellipse((x-30,390,x+30,450),fill='#ffd54a')
    elif i==2:
        d.ellipse((220,300,1060,550),fill='#67bde8',outline='#2878bc',width=8)
        d.ellipse((480,380,680,470),fill='#2878bc')
        d.polygon((480,425,420,380,420,470),fill='#2878bc')
        d.ellipse((620,410,632,422),fill='white')
        d.ellipse((810,450,870,480),fill='#777777')
        d.text((640,270),'Blue pond',font=small,fill='#244b70',anchor='mm')
    elif i==4:
        for x,scale in [(420,1.5),(850,0.7)]:
            d.line((x,500,x,550),fill='#39844a',width=12)
            d.ellipse((x-90*scale,330,x+90*scale,510),fill='#27864c',outline='#155a32',width=5)
            d.line((x,500,x,350),fill='#155a32',width=4)
        d.text((420,290),'Big',font=small,fill='#155a32',anchor='mm')
        d.text((850,400),'Small',font=small,fill='#155a32',anchor='mm')
    elif i==5:
        d.ellipse((410,280,650,460),fill='#a36ad2',outline='#63338b',width=6)
        d.ellipse((630,280,870,460),fill='#a36ad2',outline='#63338b',width=6)
        d.line((640,330,640,500),fill='#63338b',width=14)
        for x in (530,750):
            d.ellipse((x-20,340,x+20,380),fill='#f5c94c')
    if i==3:
        d.ellipse((970,200,1140,370),fill='#ffd54a')
        for x in (350,600,850):
            d.ellipse((x-55,300,x+55,365),fill='#f4c542',outline='#382d24',width=5)
            for dx in (-25,25):
                d.rectangle((x+dx-7,300,x+dx+7,365),fill='#382d24')
    d.text((640,650),'WIGGLEBERRY PALS',font=small,fill='#364b32',anchor='mm')
    im.save(png)
    subprocess.run([ff,'-loglevel','error','-y','-loop','1','-i',str(png),'-i',str(wav),'-t',str(duration/0.75+14),'-vf','fps=25,format=yuv420p','-c:v','libx264','-c:a','aac','-af','atempo=0.75,apad','-shortest',str(mp4)],check=True)
    clips.append(mp4)
listing=out/'concat.txt'
listing.write_text(''.join("file '"+p.name+"'\n" for p in clips))
subprocess.run([ff,'-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy',str(out/'color-garden.mp4')],check=True)
