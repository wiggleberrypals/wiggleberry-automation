import json, subprocess, wave, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
chapters=json.loads(Path('content/longform-002-narration.json').read_text())['chapters']
assert len(chapters)==7
out=Path(__file__).resolve().parent.parent / 'output'; out.mkdir(exist_ok=True)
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
    # Simple labeled counting cards; animal artwork still needs review.
    animals = ['Snail', 'Butterfly', 'Bee', 'Frog', 'Duck']
    if 1 <= i <= 5:
        count = i
        name = animals[i-1]
        for j in range(count):
            x = int((j+1)*1280/(count+1))
            d.ellipse((x-65,300,x+65,430),fill=colors[i],outline='#364b32',width=4)
            # Simple animal silhouettes, not final character artwork.
            if name == 'Snail':
                d.arc((x-40,320,x+40,400),0,330,fill='white',width=7)
                d.line((x-35,400,x+50,400),fill='white',width=7)
            elif name == 'Butterfly':
                for dx in (-35,35):
                    d.ellipse((x+dx-30,320,x+dx+30,395),fill='white')
                d.line((x,320,x,410),fill='#364b32',width=8)
            elif name == 'Bee':
                d.ellipse((x-35,325,x+35,405),fill='#ffd54a')
                for dx in (-15,15):
                    d.line((x+dx,330,x+dx,400),fill='#364b32',width=6)
            elif name == 'Frog':
                d.ellipse((x-35,330,x+35,400),fill='#9bd36b')
                for dx in (-20,20):
                    d.ellipse((x+dx-8,320,x+dx+8,345),fill='white')
            else:
                d.ellipse((x-35,335,x+35,400),fill='#ffd54a')
                d.polygon((x+30,350,x+55,365,x+30,380),fill='#e58a32')
            d.text((x,280),str(j+1),font=small,fill='#364b32',anchor='mm')
            d.text((x,470),name,font=small,fill='#364b32',anchor='mm')
    else:
        d.text((640,350),'Count 1 to 5',font=font,fill='#364b32',anchor='mm')
    d.text((640,650),'WIGGLEBERRY PALS',font=small,fill='#364b32',anchor='mm')
    im.save(png)
    subprocess.run([ff,'-loglevel','error','-y','-loop','1','-i',str(png),'-i',str(wav),'-t',str(duration/0.75+14),'-vf',"zoompan=z='1.04+0.025*sin(on/45)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1280x720:fps=25,format=yuv420p",'-c:v','libx264','-c:a','aac','-af','atempo=0.75,apad','-shortest',str(mp4)],check=True)
    clips.append(mp4)
listing=out/'concat.txt'
listing.write_text(''.join("file '"+p.name+"'\n" for p in clips))
subprocess.run([ff,'-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy',str(out/'garden-counting.mp4')],check=True)
