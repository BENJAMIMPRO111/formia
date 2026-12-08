"""Shared original visual identity; model glyphs are illustrative, not provider logos."""
from PIL import Image,ImageDraw
import customtkinter as ctk

def artwork(kind="brand",size=128):
    im=Image.new("RGBA",(size,size),(0,0,0,0));d=ImageDraw.Draw(im)
    c={"brand":("#cce5b7","#243027"),"qwen":("#d8c9f2","#51436d"),"llama":("#cbd9ef","#374c6c"),"gemma":("#e9d4af","#725b36"),"vision":("#c1e0d9","#36675d")}
    bg,fg=c.get(kind,c["brand"])
    d.rounded_rectangle((1,1,size-2,size-2),radius=size//4,fill=bg)
    w=max(3,size//13)
    if kind=="brand":
        for i in range(3):
            x=size*(.22+i*.21);y=size*(.69-i*.19)
            d.line((x,y,x+size*.2,y-size*.19),fill=fg,width=w)
            d.ellipse((x-w,y-w,x+w,y+w),fill=fg)
        x,y=size*.84,size*.12;d.ellipse((x-w,y-w,x+w,y+w),fill=fg)
    elif kind=="vision":
        d.ellipse((size*.2,size*.31,size*.8,size*.69),outline=fg,width=w)
        d.ellipse((size*.4,size*.4,size*.6,size*.6),fill=fg)
    elif kind=="gemma":
        d.polygon([(size*.5,size*.17),(size*.83,size*.5),(size*.5,size*.83),(size*.17,size*.5)],outline=fg,width=w)
        d.ellipse((size*.42,size*.42,size*.58,size*.58),fill=fg)
    else:
        d.arc((size*.15,size*.15,size*.85,size*.85),30,300,fill=fg,width=w)
        d.arc((size*.31,size*.31,size*.69,size*.69),210,480,fill=fg,width=w)
        d.ellipse((size*.45,size*.45,size*.55,size*.55),fill=fg)
    return im

def brand_image(size=40,kind="brand"):
    img=artwork(kind,128)
    return ctk.CTkImage(light_image=img,dark_image=img,size=(size,size))
