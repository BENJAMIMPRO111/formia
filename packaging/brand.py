"""Original installer brand artwork. No version text on user-facing assets."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from formia.visual import artwork
root=Path(__file__).parent/"assets";root.mkdir(exist_ok=True)
def font(size,bold=False):
    p=Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/("segoeuib.ttf" if bold else "segoeui.ttf")
    try:return ImageFont.truetype(str(p),size)
    except OSError:return ImageFont.load_default(size=size)
icon=artwork("brand",256);icon.save(root/"formia.ico",sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
large=Image.new("RGB",(328,628),"#202223");d=ImageDraw.Draw(large)
logo=artwork("brand",68);large.paste(logo,(28,34),logo)
d.text((28,119),"Formia",font=font(47,True),fill="#f5f4ef")
d.text((30,186),"Seu tempo,",font=font(24),fill="#cce5b7")
d.text((30,218),"de volta.",font=font(24),fill="#cce5b7")
for i in range(5):
    x=25+i*24;y=313+i*13
    d.rounded_rectangle((x,y,x+164,y+112),radius=24,outline="#3c4b3e",width=2)
points=[(48,392),(106,355),(166,392),(230,348),(283,392)]
d.line(points,fill="#cce5b7",width=3,joint="curve")
for x,y in points:d.ellipse((x-7,y-7,x+7,y+7),fill="#cce5b7")
d.text((28,570),"AUTOMAÇÃO LOCAL",font=font(15,True),fill="#b4c9ab")
large.save(root/"wizard.bmp")
small=Image.new("RGB",(110,110),"#ffffff");logo=artwork("brand",90);small.paste(logo,(10,10),logo);small.save(root/"header.bmp")
