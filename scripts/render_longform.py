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
    for j in range(3):
        x=280+j*350
        d.line((x,460,x,550),fill='#39844a',width=12)
        for dx,dy in [(0,-50),(-45,0),(45,0),(0,45)]:
            d.ellipse((x+dx-32,420+dy-32,x+dx+32,420+dy+32),fill=colors[i])
        d.ellipse((x-30,390,x+30,450),fill='#ffd54a')
    d.text((640,650),'WIGGLEBERRY PALS',font=small,fill='#364b32',anchor='mm')
    im.save(png)
    subprocess.run([ff,'-loglevel','error','-y','-loop','1','-i',str(png),'-i',str(wav),'-t',str(duration/0.75+10),'-vf','fps=25,format=yuv420p','-c:v','libx264','-c:a','aac','-af','atempo=0.75,apad','-shortest',str(mp4)],check=True)
    clips.append(mp4)
listing=out/'concat.txt'
listing.write_text(''.join("file '"+p.name+"'\n" for p in clips))
subprocess.run([ff,'-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy',str(out/'color-garden.mp4')],check=True)
