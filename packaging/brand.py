"""Generate original Formia installer assets. Run with Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
root=Path(__file__).parent/"assets"
root.mkdir(exist_ok=True)
def font(size,bold=False):
    p=Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/("segoeuib.ttf" if bold else "segoeui.ttf")
    try:return ImageFont.truetype(str(p),size)
    except OSError:return ImageFont.load_default(size=size)
def mark(draw,x,y,n):
    draw.rounded_rectangle((x,y,x+n,y+n),radius=n//5,fill="#c8e5ae")
    draw.rounded_rectangle((x+n*.31,y+n*.22,x+n*.46,y+n*.79),radius=n*.06,fill="#192419")
    draw.rounded_rectangle((x+n*.31,y+n*.22,x+n*.72,y+n*.35),radius=n*.04,fill="#192419")
    draw.rounded_rectangle((x+n*.31,y+n*.46,x+n*.64,y+n*.58),radius=n*.04,fill="#192419")
    draw.ellipse((x+n*.61,y+n*.66,x+n*.75,y+n*.80),fill="#192419")
icon=Image.new("RGBA",(256,256),(0,0,0,0));mark(ImageDraw.Draw(icon),4,4,248)
icon.save(root/"formia.ico",sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
large=Image.new("RGB",(328,628),"#202b22")
d=ImageDraw.Draw(large)
for y in range(628):
    t=y/628
    d.line((0,y,328,y),fill=(int(27+8*t),int(40+10*t),int(30+8*t)))
for j in range(4):
    off=j*25
    d.rounded_rectangle((42+off,330+off//2,288+off,510+off//2),radius=24,outline="#405d40",width=2)
for x,y in [(82,390),(164,436),(246,480)]:
    d.rounded_rectangle((x-20,y-20,x+20,y+20),radius=8,fill="#c8e5ae")
    d.ellipse((x-4,y-4,x+4,y+4),fill="#203322")
d.line((82,390,164,436,246,480),fill="#c8e5ae",width=3)
mark(d,28,35,64)
d.text((28,122),"formia",font=font(48,True),fill="#f2f3ef")
d.text((29,186),"LOCAL AUTOMATION",font=font(18,True),fill="#c8e5ae")
d.text((29,211),"STUDIO",font=font(18,True),fill="#c8e5ae")
d.text((29,570),"OPEN SOURCE  /  1.3",font=font(17,True),fill="#c8e5ae")
large.save(root/"wizard.bmp")
small=Image.new("RGB",(110,110),"#ffffff");mark(ImageDraw.Draw(small),10,10,90);small.save(root/"header.bmp")
