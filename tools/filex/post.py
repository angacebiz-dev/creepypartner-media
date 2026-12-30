import json,subprocess,glob,os,numpy as np,cv2,re
from PIL import ImageFilter
from PIL import Image,ImageDraw,ImageFont
D='/home/claude/fx/';FPS=24;W,H=1920,1080
tl=json.load(open('tl.json'));ks=[r[0] for r in tl];st={r[0]:(0 if i==0 else r[1]-.15) for i,r in enumerate(tl)};T=80.1
en={k:(st[ks[i+1]] if i+1<len(ks) else T) for i,k in enumerate(ks)}
F=lambda s:ImageFont.truetype(D+'ArchivoBlack-Regular.ttf',s);TY=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf',30)
RED=(222,62,44)
# text cards: scene, in, out (video secs), text, x, y, size
C=[(.5,2.6,"JANUARY 2, 1935",110,110,92),(2.8,5.2,"KANSAS CITY,\nMISSOURI",110,110,92),(st['D']+3.2,en['D'],"10TH FLOOR",110,110,80),(st['G']+.2,st['G']+3,"JANUARY 4",110,110,92),(st['H']+5.4,en['H'],"SOMEBODY TIED HIM UP",110,900,66),(st['K']+.2,st['K']+2.2,"JANUARY 5",110,110,92)]
def card(txt,x,y,s,a):
    g=Image.new('L',(W,H),0);b=ImageDraw.Draw(g).multiline_textbbox((x,y),txt,font=F(s),spacing=6);ImageDraw.Draw(g).rectangle((b[0]-30,b[1]-22,b[2]+30,b[3]+22),fill=int(225*a));g=g.filter(ImageFilter.GaussianBlur(16))
    im=Image.new('RGBA',(W,H),(0,0,0,0));im.putalpha(g);ImageDraw.Draw(im).multiline_text((x,y),txt,font=F(s),fill=(*RED,int(255*a)),spacing=6);return np.asarray(im)
def over(f,o):
    a=o[...,3:4].astype(np.float32)/255;return (f*(1-a)+o[...,2::-1]*a).astype(np.uint8)
rng=np.random.default_rng(1);GR=[cv2.resize(cv2.GaussianBlur(rng.normal(0,11,(540,960)).astype(np.float32),(0,0),.7),(W,H)) for _ in range(8)]
yy,xx=np.mgrid[0:H,0:W];V=(1-.42*np.clip(np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))-.45,0,1))[...,None].astype(np.float32)
lut=np.clip(255*np.power(np.arange(256)/255,.80)*1.16-7,0,255).astype(np.uint8)
def interp(k):
    step=1 if k in 'DGHI' else 2;fr=12/step
    if k=='G':fr=12*48/82
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(fr),'-pattern_type','glob','-i',f'r/{k}/*.jpg','-vf',f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale={W}:{H}:flags=lanczos",'-c:v','libx264','-crf','12','-preset','veryfast','-pix_fmt','yuv444p',f'i_{k}.mp4'],check=True)
def main():
    for k in ks:
        if not os.path.exists(f'i_{k}.mp4'): interp(k)
    n=int(T*FPS);pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','v.mp4'],stdin=subprocess.PIPE)
    ph=cv2.imread('/home/claude/partner/wk/hpres/f05.jpg',0);cr=json.load(open('/home/claude/partner/wk/hpres/credits.json'))['f05.jpg']
    cap=None;cur=None;last=None
    for i in range(n):
        t=i/FPS;k=[q for q in ks if st[q]<=t][-1]
        if k!=cur: cur=k;cap=cv2.VideoCapture(f'i_{k}.mp4')
        ok,f=cap.read()
        if ok:last=f
        f=last.copy()
        PT=(st['B'],st['B']+2.7)
        if PT[0]<=t<PT[1]:   # the real hotel
            p=(t-PT[0])/2.7;z=1.0+.06*p;h0,w0=ph.shape;cw=int(w0/z);chh=int(cw*9/16);y0=int(h0*.02+p*10);x0=(w0-cw)//2
            g=cv2.resize(ph[y0:y0+chh,x0:x0+cw],(W,H),interpolation=cv2.INTER_CUBIC);f=cv2.cvtColor(g,cv2.COLOR_GRAY2BGR)
        f=cv2.LUT(f,lut).astype(np.float32)*V+GR[i%8][...,None];f=np.clip(f,0,255).astype(np.uint8)
        im=None
        for a,b,x,X,Y,s in C:
            if a<=t<b:f=over(f,card(x,X,Y,s,min(1,(t-a)/.12)))
        if PT[0]<=t<PT[1]:
            im=Image.fromarray(f);ImageDraw.Draw(im).text((60,H-70),"Hotel President today. Photo: Paul Sableman / CC BY",font=TY,fill=(235,235,235),stroke_width=4,stroke_fill=(0,0,0));f=np.asarray(im).copy()
        if .5<=t<5.2:
            im=Image.fromarray(f);ImageDraw.Draw(im).text((60,H-70),'3D scenes are illustrations',font=TY,fill=(200,200,200),stroke_width=4,stroke_fill=(0,0,0));f=np.asarray(im).copy()
        if t>st['L']+5.2:      # title
            a=min(1,(t-st['L']-5.2)/.8);f=(f*(1-.75*a)).astype(np.uint8);im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
            d.text((W/2,470),"1046",font=F(330),fill=(*RED,int(255*a)),anchor='mm');d.text((W/2,700),"THE MAN WITH NO NAME",font=F(76),fill=(235,235,235,int(255*a)),anchor='mm');f=over(f,np.asarray(im))
        if t>T-.7:f=(f*max(0,(T-t)/.7)).astype(np.uint8)
        pr.stdin.write(np.ascontiguousarray(f).tobytes())
    pr.stdin.close();pr.wait()
if __name__=='__main__':main()
