import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
WK="/home/claude/partner/wk/"; S="/home/claude/creepypartner-media/tools/specs/"; F="/home/claude/partner/fonts/"
OUT="/home/claude/creepypartner-media/thumbs/"
JOBS=[("lf_dark11","v_win2","win2/f16.jpg","THE HOUSE|OF 13s"),
("lf_dark12","v_okc","okc/f03.jpg","IT WASN'T AT|THE CORRAL"),
("lf_dark13","v_bul","bul/f01.jpg","THE SHERIFF|NEVER LEFT"),
("lf_dark14","v_wtp","wtp/f07.jpg","BUTCH CASSIDY'S|PRISON"),
("lf_dark15","v_clown","ton/f09.jpg","THE CLOWN|MOTEL"),
("lf_dark16","v_linc","linc/f08.jpg","THEY TRIED TO|STEAL LINCOLN"),
("lf_dark17","v_kwc","kwc/f25.jpg","\"I TOLD YOU|I WAS SICK\""),
("lf_dark18","v_joli","joli/f13.jpg","THE ANGEL|OF JOLIET")]
if len(sys.argv)>=4: JOBS=[(sys.argv[1],sys.argv[4] if len(sys.argv)>4 else "",sys.argv[2],sys.argv[3])]
# usage: python3 tools/thumbs.py lf_darkNN folder/fNN.jpg "LINE ONE|LINE TWO" [spec_dir_for_credits] [RED LABEL TEXT]
LABEL=sys.argv[5] if len(sys.argv)>5 else "4 DARK PLACES YOU CAN VISIT"
A=lambda s: ImageFont.truetype(F+"Anton-Regular.ttf",s)
for lf,v,img,txt in JOBS:
    p=WK+img
    if not os.path.exists(p): print(lf,"no photo yet"); continue
    folder,fn=img.split('/')
    cr={}
    for c in [WK+folder+"/credits.json", S+v+f"/credits_{folder}.json"]:
        if os.path.exists(c): cr=json.load(open(c)).get(fn,{}); 
        if cr: break
    im=Image.open(p).convert("RGB"); W,H=1280,720
    sc=max(W/im.width,H/im.height); im=im.resize((int(im.width*sc)+1,int(im.height*sc)+1))
    im=im.crop(((im.width-W)//2,(im.height-H)//2,(im.width-W)//2+W,(im.height-H)//2+H))
    im=ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(0.8)).enhance(1.15)
    grad=Image.new("L",(W,H)); gd=ImageDraw.Draw(grad)
    for x in range(W): gd.line([(x,0),(x,H)],fill=int(220*max(0,1-x/(W*0.75))))
    im=Image.composite(Image.new("RGB",(W,H),(0,0,0)),im,grad)
    d=ImageDraw.Draw(im)
    d.rectangle((50,48,50+d.textlength(LABEL,font=A(40))+24,48+58),fill=(190,20,20))
    d.text((62,52),LABEL,font=A(40),fill=(255,255,255))
    l1,l2=txt.split('|'); size=150
    while max(d.textlength(l1,font=A(size)),d.textlength(l2,font=A(size)))>760: size-=6
    for i,(l,col) in enumerate([(l1,(255,255,255)),(l2,(255,214,0))]):
        y=190+i*int(size*1.15)
        d.text((50,y),l,font=A(size),fill=col,stroke_width=6,stroke_fill=(0,0,0))
    if cr:
        c=f"Photo: {cr.get('artist','')} / {cr.get('license','')}"
        d.text((W-12-d.textlength(c,font=A(20)),H-32),c,font=A(20),fill=(200,200,200),stroke_width=2,stroke_fill=(0,0,0))
    o=OUT+f"thumb_{lf}.jpg"; im.save(o,quality=90); print(lf,"ok",o, cr.get('artist'))
