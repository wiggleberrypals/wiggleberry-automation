import json, subprocess, wave, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
chapters=json.loads(Path('content/longform-002-narration.json').read_text())['chapters']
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
    # Simple labeled counting cards; animal artwork still needs review.
    animals = ['Snail', 'Butterfly', 'Bee', 'Frog', 'Duck']
    if 1 <= i <= 5:
        count = i
        name = animals[i-1]
        for j in range(count):
            x = int((j+1)*1280/(count+1))
            d.ellipse((x-65,300,x+65,430),fill=colors[i],outline='#364b32',width=4)
            d.text((x,365),str(j+1),font=font,fill='white',anchor='mm')
            d.text((x,470),name,font=small,fill='#364b32',anchor='mm')
    else:
        d.text((640,350),'Count 1 to 5',font=font,fill='#364b32',anchor='mm')
    d.text((640,650),'WIGGLEBERRY PALS',font=small,fill='#364b32',anchor='mm')
    im.save(png)
    subprocess.run([ff,'-loglevel','error','-y','-loop','1','-i',str(png),'-i',str(wav),'-t',str(duration/0.75+14),'-vf','fps=25,format=yuv420p','-c:v','libx264','-c:a','aac','-af','atempo=0.75,apad','-shortest',str(mp4)],check=True)
    clips.append(mp4)
listing=out/'concat.txt'
listing.write_text(''.join("file '"+p.name+"'\n" for p in clips))
subprocess.run([ff,'-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy',str(out/'color-garden.mp4')],check=True)
