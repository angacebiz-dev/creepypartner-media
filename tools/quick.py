"""QUICK POSTS: 8-9 s "question" / "true creepy fact" TikToks (Lodo, Dec 28 2026).
Usage: python3 quick.py batch.json [--only id,id]
batch: [{id, img (rel. to wk), text (\\n = line break), tail "(creepiest story wins)", sound 1|2|3, focus 0-1, focus_x 0-1, bright 1.0, dur 8.5}]
Look: black frame, one real photo in the middle (1080x1080), white TikTok Sans with black outline, tiny photo credit, our own synth sound (no TikTok/AI audio).
"""
import json, os, re, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
WK="/home/claude/partner/wk/"; OUT="/home/claude/partner/quick/"; os.makedirs(OUT,exist_ok=True)
W,H,FPS=1080,1920,30; BOX=1180; TOP=(H-BOX)//2-40
def font(s,w=700):
    f=ImageFont.truetype("/home/claude/partner/fonts/TikTokSans.ttf",s)
    try: f.set_variation_by_axes([{b'Weight':w,'Weight':w}.get(a['name'],a['default']) for a in f.get_variation_axes()])
    except Exception as e: print("font",e)
    return f
def credit(p):
    c=WK+os.path.dirname(p)+"/credits.json"
    m=json.load(open(c)).get(os.path.basename(p)) if os.path.exists(c) else None
    return "" if not m else f"Photo: {re.sub(r'\\s+',' ',m.get('artist','?'))[:40]} / {m.get('license')} / {m.get('src','Flickr')}"
def wrap(d,t,f,mx):
    out=[]
    for para in t.split("\n"):
        cur=""
        for w in para.split():
            if d.textlength((cur+" "+w).strip(),font=f)<=mx: cur=(cur+" "+w).strip()
            else: out.append(cur); cur=w
        out.append(cur)
    return out
def sound(kind,dur,path):
    SR=48000; n=int(SR*dur); t=np.arange(n)/SR; rng=np.random.default_rng(kind)
    def env(a,b): return np.clip(t/a,0,1)*np.clip((dur-t)/b,0,1)
    sub=(np.sin(2*np.pi*41*t)+.6*np.sin(2*np.pi*41.7*t))*.5
    x=.34*sub
    if kind==1:   # bowed-metal cluster sliding up, breath noise
        for f0,df,a in [(587,16,.10),(622,-10,.09),(933,22,.06),(1245,-28,.035)]:
            ph=2*np.pi*np.cumsum(f0+df*t/dur*2+4*np.sin(2*np.pi*.31*t+f0))/SR
            x+=a*np.sin(ph+1.4*np.sin(ph*.5))*(.55+.45*np.sin(2*np.pi*(.17+f0/9000)*t+f0))
        nz=sosfilt(butter(2,[500,1400],btype="band",fs=SR,output="sos"),rng.standard_normal(n)); x+=.10*nz*(.5+.5*np.sin(2*np.pi*.24*t-1.4))**2
    elif kind==2: # broken lullaby, detuned, far away
        for k,(s0,f) in enumerate(zip(np.arange(.3,dur-.6,.92),[659.3,622.3,659.3,493.9,587.3,466.2,440,415.3,392,369.9])):
            i=int(s0*SR); L=min(int(1.9*SR),n-i); tt=np.arange(L)/SR; g=f*.985*(1-.004*k)
            x[i:i+L]+=.23*np.exp(-2.6*tt)*(np.sin(2*np.pi*g*tt)+.35*np.sin(2*np.pi*g*2.76*tt)*np.exp(-6*tt))
        x+=.05*np.sin(2*np.pi*np.cumsum(1480+18*np.sin(2*np.pi*.4*t))/SR)*np.clip(t/dur,0,1)**2
    else:         # heartbeat + rising whine
        for s0 in np.arange(.2,dur-.4,1.05):
            for off,a in ((0,.8),(.24,.5)):
                i=int((s0+off)*SR); L=min(int(.35*SR),n-i); tt=np.arange(L)/SR
                x[i:i+L]+=a*np.exp(-13*tt)*np.sin(2*np.pi*(62-26*tt/.35)*tt)
        ph=2*np.pi*np.cumsum(500+260*(t/dur)**1.6)/SR; x+=.10*(t/dur)*(np.sin(ph)+.8*np.sin(ph*1.059)+.4*np.sin(ph*2.01))
    ir=np.exp(-np.linspace(0,7,int(2.2*SR)))*rng.standard_normal(int(2.2*SR)); ir/=np.sqrt((ir**2).sum())
    wet=fftconvolve(x,ir)[:n]; x=.62*x+.55*wet
    x*=env(.12,.25); x=x/np.abs(x).max()*.8
    r=np.roll(x,int(.011*SR)); wavfile.write(path,SR,np.stack([.8*x+.2*r,.2*x+.8*r],1).astype(np.float32))
def make(q):
    dur=q.get("dur",8.5); im=Image.open(WK+q["img"]).convert("RGB")
    s=max(W*1.09/im.width,BOX*1.09/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    cw,ch=int(W*1.09),int(BOX*1.09); x0=int((im.width-cw)*q.get("focus_x",.5)); y0=int((im.height-ch)*q.get("focus",.5))
    im=ImageEnhance.Brightness(im.crop((x0,y0,x0+cw,y0+ch))).enhance(q.get("bright",1.0)); im=ImageEnhance.Color(im).enhance(q.get("color",.75)); a=np.asarray(im)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    size=66; 
    while True:
        f=font(size); L=wrap(d,q["text"],f,860)
        if len(L)<=6 or size<50: break
        size-=4
    if q.get("tail"): L+=wrap(d,q["tail"],f,860)
    lh=int(size*1.27); y=q.get("y",TOP+BOX-lh*len(L)-90)
    for l in L:
        d.text(((W-d.textlength(l,font=f))/2,y),l,font=f,fill=(255,255,255,255),stroke_width=6,stroke_fill=(0,0,0,255)); y+=lh
    c=credit(q["img"]); fc=font(22,500); d.text((28,TOP+BOX+14),c,font=fc,fill=(150,150,150,255))
    O=np.asarray(ov).astype(np.float32); al=O[...,3:]/255; rgb=O[...,:3]
    snd=OUT+q["id"]+".wav"; sound(q.get("sound",1),dur,snd); out=OUT+f"CP_Q_{q['id']}.mp4"
    ff=subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",snd,
        "-af","loudnorm=I=-17:TP=-2:LRA=9","-c:v","libx264","-preset","veryfast","-crf","24","-maxrate","9M","-bufsize","18M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
    N=int(dur*FPS); rng=np.random.default_rng(1); gr=[rng.normal(0,2.5,(BOX,W,1)).astype(np.float32) for _ in range(6)]
    for k in range(N):
        z=1+.085*(k/N); M=np.array([[cw/W/z,0,(cw-cw/z)/2],[0,ch/BOX/z,(ch-ch/z)/2]],np.float32)
        p=cv2.warpAffine(a,M,(W,BOX),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP).astype(np.float32)
        fl=1-.16*(np.sin(k*1.7)*np.sin(k*.37)>.72); p=p*fl+gr[k%6]
        fr=np.zeros((H,W,3),np.float32); fr[TOP:TOP+BOX]=p; fr=fr*(1-al)+rgb*al
        ff.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
    subprocess.run(["ffmpeg","-loglevel","error","-y","-ss","4","-i",out,"-frames:v","1","-vf","scale=360:640",OUT+q["id"]+".png"]); print(out,os.path.getsize(out)//1000,"KB",len(L),"lines",flush=True)
if __name__=="__main__":
    B=json.load(open(sys.argv[1])); only=sys.argv[sys.argv.index("--only")+1].split(",") if "--only" in sys.argv else None
    for q in B:
        if not only or q["id"] in only: make(q)
