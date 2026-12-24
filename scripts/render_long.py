import json, subprocess, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ff = imageio_ffmpeg.get_ffmpeg_exe()
out = Path("output")
out.mkdir(exist_ok=True)
work = Path("long-work")
work.mkdir(exist_ok=True)
chapters = [
("Welcome to the garden", "#f2a0b5", "Hello, little friends! Welcome to the color garden. I am Bibi. Today we will explore five wonderful colors. Are you ready? Let's look around and say hello to the flowers!", "Bibi"),
("The missing red flower", "#e34b4b", "Look at these red flowers! Red is a bright and beautiful color. Can you find the red apple too? Let's count the flowers together. One, two, three! Three red flowers!", "Red"),
("The blue pond", "#458be3", "Now we are at the blue pond. Look at the blue water. Can you find the blue balloon? Blue is the color of this pond. Is the apple red or blue? Yes, red!", "Blue"),
("Yellow sunshine", "#e9bc19", "Look up at the yellow sun! Yellow is bright and cheerful. Can you see the yellow banana? Let's count the bees. One, two, three! Three little bees in the sunshine.", "Yellow"),
("Green leaves", "#45a85c", "Here are some green leaves. Green is the color of these leaves. Look for the green frog. Can you find a big leaf? Can you find a small leaf? Great looking!", "Green"),
("Purple butterfly", "#9562c8", "Look at the purple butterfly. Purple is such a lovely color. Can you find the purple grapes? Let's remember our colors: red, blue, yellow, green, and purple!", "Purple"),
("Color garden celebration", "#f2a0b5", "We found five colors today! Red, blue, yellow, green, and purple. You did a wonderful job exploring with me. Thank you for visiting the color garden. Bye bye, little friends!", "Bye!")
]
clips=[]
for i,(title,color,speech,word) in enumerate(chapters):
    wav=work/f"{i}.wav"; png=work/f"{i}.png"; mp4=work/f"{i}.mp4"
    subprocess.run(["python","-m","piper","-m","voice.onnx","-f",str(wav)],input=speech,text=True,check=True)
    with wave.open(str(wav)) as w: voice_duration=w.getnframes()/w.getframerate()
    duration=max(35,voice_duration+3)
    im=Image.new("RGB",(1280,720),"#fff4df"); d=ImageDraw.Draw(im)
    d.rounded_rectangle((80,100,1200,620),50,fill=color)
    f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",72)
    small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",36)
    d.text((640,330),word,font=f,fill="white",anchor="mm")
    d.text((640,540),"WIGGLEBERRY PALS",font=small,fill="white",anchor="mm")
    im.save(png)
    subprocess.run([ff,"-loglevel","error","-y","-loop","1","-i",str(png),"-i",str(wav),"-t",str(duration),"-vf","fps=25,format=yuv420p","-c:v","libx264","-c:a","aac","-af","apad","-shortest",str(mp4)],check=True)
    clips.append(mp4)
listing=work/"concat.txt"
listing.write_text("".join("file '"+p.name+"'\n" for p in clips))
target=out/"long-001-color-garden.mp4"
subprocess.run([ff,"-loglevel","error","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(target)],check=True)
check=subprocess.run([ff,"-i",str(target),"-f","null","-"],capture_output=True,text=True)
assert check.returncode==0 and "1280x720" in check.stderr and "Audio:" in check.stderr,check.stderr
(out/"long-quality.json").write_text(json.dumps({"decode":"passed","chapters":len(chapters),"file":target.name},indent=2))
