import cv2,subprocess,json,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
O='/home/claude/partner/wk/p_bb/'; PG={}
def page(p):
    if p not in PG:
        subprocess.run(['pdftoppm','-r','110','-f',str(p),'-l',str(p),'-jpeg','-singlefile','/home/claude/dl/bb.pdf','/tmp/pg_x'],check=True,stderr=subprocess.DEVNULL); PG[p]=cv2.imread('/tmp/pg_x.jpg')
    return PG[p]
D=dict(
card=(1,.05,.25,.93,[]), notagree=(1,.33,.25,.90,[(.572,.362,.845,.397)]), notagree2=(1,.50,.295,.88,[(.572,.362,.845,.397)]),
tel0=(47,.13,.09,.83,[(.395,.229,.54,.253)]), star=(47,.13,.17,.83,[(.225,.318,.775,.342),(.15,.348,.44,.372)]), light=(47,.13,.585,.83,[(.155,.647,.605,.671),(.39,.676,.76,.70),(.38,.706,.81,.73)]),
form=(28,.05,.43,.92,[(.40,.695,.905,.722)]), n103=(24,.05,.09,.90,[(.545,.172,.885,.2)]), s103=(31,.05,.09,.90,[(.51,.18,.79,.208)]), sdist=(31,.05,.12,.90,[(.52,.268,.755,.298)]),
sketchN=(22,.05,.74,.55,[]), sketchS=(30,.25,.765,.75,[]), neverN=(24,.05,.60,.90,[(.165,.81,.755,.845)]), neverS=(31,.05,.60,.90,[(.175,.815,.86,.85)]),
noN=(22,.05,.115,.90,[(.565,.14,.655,.168)]), noS=(30,.05,.115,.90,[(.585,.132,.645,.158)]), waited=(30,.05,.17,.90,[(.33,.303,.90,.335)]),
photo=(52,.04,.13,.86,[(.06,.23,.44,.255)]), venus=(52,.04,.37,.86,[(.145,.544,.79,.568),(.06,.574,.13,.598)]), radar=(36,.08,.07,.85,[(.15,.249,.775,.271),(.15,.278,.24,.3)]),
letter=(34,.13,.31,.83,[(.17,.37,.79,.419)]), scram=(3,.08,.36,.86,[(.652,.503,.815,.522),(.135,.519,.41,.538)]), judge=(67,.05,.19,.95,[(.075,.219,.88,.27)]), judge1=(56,0,.03,.95,[]), judge2=(67,.05,.26,.95,[(.075,.32,.89,.352)]),
echo1=(50,.05,.35,.95,[(.075,.359,.90,.383),(.075,.388,.90,.412),(.075,.418,.235,.442)]), echo=(50,.17,.53,.90,[(.198,.711,.49,.73),(.198,.711,.86,.746)]), balloon=(49,.05,.08,.95,[]), powers=(42,.13,.70,.83,[(.62,.85,.765,.872),(.15,.881,.79,.903),(.15,.914,.21,.936)]), phys=(1,.04,.52,.54,[(.085,.632,.165,.655)]),
report=(3,.05,.05,.95,[]), camera=(46,.08,.1,.92,[]), neg1=(79,.2,.25,.8,[]), neg2=(74,.2,.25,.8,[]))
cr={}
for n,(p,x0,y0,x1,hl) in D.items():
    a=page(p).astype(np.float32); h,w=a.shape[:2]
    for (l,t,r,b) in hl: a[int(t*h):int(b*h),int(l*w):int(r*w)]*=np.array([.35,.86,1.0],np.float32)
    cw=(x1-x0)*w; ch=cw*9/16; c=a[int(y0*h):int(y0*h+ch),int(x0*w):int(x1*w)]
    cv2.imwrite(O+n+'.jpg',cv2.resize(c,(2200,1238),interpolation=cv2.INTER_CUBIC),[1,92]); cr[n+'.jpg']={"artist":"U.S. Air Force","license":"public domain","src":"Project Blue Book","text":f"Real Air Force case file, Project Blue Book, 1966, page {p} of 90 (public domain){'. Highlight added' if hl else ''}"}
# map + sky
F=lambda s:ImageFont.truetype('/home/claude/partner/fonts/SpecialElite.ttf',s); W,H=2200,1238
def base(): 
    rng=np.random.default_rng(1); return Image.fromarray((np.clip(np.full((H,W,3),(24,27,32),float)+rng.normal(0,3,(H,W,1)),0,255)).astype('uint8'))
im=base(); d=ImageDraw.Draw(im); la0,lo0=41.30,-81.62; k=1100
P=lambda la,lo:(130+(lo-lo0)*k*.755*1.25,90+(la0-la)*k*1.13)
sl=P(41.30,-80.519)[0]; 
for y in range(0,H,34): d.line([(sl,y),(sl,y+18)],fill=(120,120,118),width=5)
d.text((sl-250,H-190),"OHIO",font=F(72),fill=(95,98,102)); d.text((sl+60,60),"PENNSYLVANIA",font=F(64),fill=(95,98,102))
T=dict(Mantua=(41.284,-81.224),Ravenna=(41.158,-81.242),Atwater=(41.024,-81.17),Salem=(40.901,-80.857),EastPalestine=(40.834,-80.540),Rochester=(40.702,-80.287),Conway=(40.66,-80.239),Pittsburgh=(40.44,-79.996),Youngstown=(41.1,-80.65))
rt=[T['Atwater'],(41.0,-81.0),T['Salem'],T['EastPalestine'],(40.77,-80.42),T['Rochester'],T['Conway']]
d.line([P(*p) for p in rt],fill=(214,64,48),width=14,joint='curve')
for n,p in T.items():
    x,y=P(*p); on=n in('Atwater','EastPalestine','Conway'); r=20 if on else 10
    if y>H-30: continue
    d.ellipse([x-r,y-r,x+r,y+r],fill=(236,226,205) if on else (150,150,146)); lab={'EastPalestine':'East Palestine'}.get(n,n); left=n in('Conway','Rochester')
    wd=d.textlength(lab,font=F(58 if on else 44)); d.text((x+34,y-34) if not (n=='Rochester' or n=='EastPalestine') else ((x+34,y-60) if n=='Rochester' else (x+24,y-84)),lab,font=F(58 if on else 44),fill=(236,226,205) if on else (165,165,160))
im.save(O+'map.jpg',quality=93); cr['map.jpg']={"text":"Our map of the route (straight lines between towns, not every bend)"}
im=base(); d=ImageDraw.Draw(im); arr=np.asarray(im).astype(float); g=np.linspace(0,1,H)[:,None,None]; arr=np.clip(arr*(.5+.3*g)+g**3*np.array([90,62,48])*.9,0,255); im=Image.fromarray(arr.astype('uint8')); d=ImageDraw.Draw(im); hz=760
X=lambda az:200+(az-90)*40; Y=lambda al:hz-al*27
rng=np.random.default_rng(5)
for _ in range(120): x,y=rng.integers(0,W),rng.integers(0,hz-120); d.ellipse([x-1,y-1,x+1,y+1],fill=(150,150,150))
d.rectangle([0,hz,W,H],fill=(10,11,13)); xr=X(117)
d.polygon([(xr-10,hz),(xr+10,hz),(xr+230,H),(xr-230,H)],fill=(42,43,46)); d.line([(xr,hz),(xr,H)],fill=(190,180,120),width=6)
for az,l in((90,'EAST'),(112.5,''),(135,'SOUTHEAST')): 
    if l: d.text((X(az)-(0 if az==90 else 240),hz+30),l,font=F(46),fill=(150,150,146))
d.text((xr+250,hz+90),"the road to Conway",font=F(46),fill=(205,200,185))
gl=Image.new('RGB',(W,H)); gd=ImageDraw.Draw(gl); vx,vy=X(111),Y(12); gd.ellipse([vx-34,vy-34,vx+34,vy+34],fill=(230,235,255)); mx,my=X(106),Y(4); gl=gl.filter(ImageFilter.GaussianBlur(22)); im=Image.fromarray(np.clip(np.asarray(im).astype(int)+np.asarray(gl),0,255).astype('uint8')); d=ImageDraw.Draw(im)
d.ellipse([vx-11,vy-11,vx+11,vy+11],fill=(255,255,255)); d.text((vx+50,vy-30),"VENUS",font=F(64),fill=(240,234,220))
r=30; m=Image.new('L',(W,H)); md=ImageDraw.Draw(m); md.ellipse([mx-r,my-r,mx+r,my+r],fill=255); md.ellipse([mx-r-13,my-r-10,mx+r-13,my+r-10],fill=0); im.paste((240,232,205),(0,0),m); d.text((mx-300,my-30),"MOON",font=F(64),fill=(240,234,220))
d.text((70,60),"Sky from Atwater, Ohio, 5:06 AM, April 17, 1966",font=F(54),fill=(205,200,185))
im.save(O+'sky.jpg',quality=93); cr['sky.jpg']={"text":"Our chart, worked out with astronomy software (PyEphem). Sizes not to scale"}
json.dump(cr,open(O+'credits.json','w'),indent=1)
import glob,os
fs=sorted(glob.glob(O+'*.jpg')); th=[]
for f in fs:
    x=cv2.resize(cv2.imread(f),(480,270)); cv2.putText(x,os.path.basename(f),(5,20),0,.6,(0,0,255),2); th.append(x)
while len(th)%4: th.append(np.zeros((270,480,3),np.uint8))
cv2.imwrite('/tmp/bbs.jpg',np.vstack([np.hstack(th[i:i+4]) for i in range(0,len(th),4)]),[1,88])
