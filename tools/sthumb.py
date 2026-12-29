"""Story thumbnail: python3 sthumb.py wk/img.jpg "line one" "red line" out.jpg [bright] [focus_x] [focus_y] [zoom]"""
import sys; from PIL import Image,ImageDraw,ImageFont,ImageEnhance
import numpy as np
a=sys.argv; im=Image.open(a[1]).convert("RGB"); br,fx,fy,z=[float(a[i]) if len(a)>i else d for i,d in ((5,1.0),(6,.5),(7,.5),(8,1.0))]
W,H=1280,720; k=max(W/im.width,H/im.height)*z; im=im.resize((int(im.width*k)+1,int(im.height*k)+1),Image.LANCZOS); x=int((im.width-W)*fx); y=int((im.height-H)*fy); im=im.crop((x,y,x+W,y+H))
im=ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(br)).enhance(1.15); g=np.linspace(0,1,H)[:,None,None]; A=np.asarray(im).astype(float); A*=1-.75*np.clip((g-.45)/.5,0,1); im=Image.fromarray(A.astype("uint8")); d=ImageDraw.Draw(im)
def T(t,y,c,s):
    f=ImageFont.truetype("/home/claude/partner/fonts/SpecialElite.ttf",s)
    while d.textlength(t,font=f)>1160: s-=4; f=ImageFont.truetype("/home/claude/partner/fonts/SpecialElite.ttf",s)
    d.text((56,y),t,font=f,fill=c,stroke_width=8,stroke_fill=(0,0,0))
T(a[2],445,(246,241,231),128); T(a[3],575,(232,58,46),116); im.save(a[4],quality=92)
