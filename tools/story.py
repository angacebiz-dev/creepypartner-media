"""STORY: 8-20 min true-story YouTube videos (Lodo, Dec 28 2026). Forest/road footage + photos, typewriter text, calm voice. No Partner face.
Usage: python3 story.py <wk dir>/spec.json [--voice-only] [--revoice] [--sheet] [--rerender]
spec {id, speed, lines:[{id, text, pause, chapter "ONE|THE GAME", card "typed text" , hit, shots:[{img|vid, t (clip start s), label, tint night|grey|dark|cold|null, mode in|out|pan|panl|doc, scrim true (dark caption band for bright pages), focus, focus_x}]}]}
"card" = the words are typed on screen (black if no shots). Paths relative to /home/claude/partner/wk. Output CP_STORY_<id>.mp4 (<95 MB) + sheet.jpg
"""
import json, os, re, subprocess, sys, multiprocessing as mp
import numpy as np, soundfile as sf, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
sys.path[:0]=["/home/claude/partner/video02","/home/claude/partner"]
WK="/home/claude/partner/wk/"; F="/home/claude/partner/fonts/SpecialElite.ttf"; W,H,FPS=1920,1080,24
spec=json.load(open(sys.argv[1])); OUT=os.path.dirname(os.path.abspath(sys.argv[1])); os.chdir(OUT); ID=spec["id"]; LN=spec["lines"]
if not os.path.exists("voice.wav") or "--revoice" in sys.argv:
    from tts import creepy
    from spoken import speak
    from kokoro_onnx import Kokoro
    k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin'); SR=44100; t=.8; au=[np.zeros(int(SR*t))]; tl=[]
    for L in LN:
        key=re.sub(r"\W","",L["id"]); sg=f"seg_{key}.wav"; tx=f"seg_{key}.txt"
        if L.get("text"):
            if not (os.path.exists(sg) and os.path.exists(tx) and open(tx).read()==L["text"]):
                s,sr=speak(k,L["text"],voice="bm_lewis",speed=spec.get("speed",.9),lang="en-us"); sf.write("tmp.wav",s,sr); creepy("tmp.wav",sg,semis=-2.0); open(tx,"w").write(L["text"])
            a,_=sf.read(sg); a=a.mean(1) if a.ndim>1 else a; nz=np.where(np.abs(a)>.01)[0]; a=a[max(nz[0]-400,0):nz[-1]+1500]
        else: a=np.zeros(int(SR*L.get("hold",4)))
        pre=2.6 if L.get("chapter") else 0; au.append(np.zeros(int(SR*pre))); t+=pre; d=len(a)/SR
        tl.append([L["id"],round(t,3),round(t+d,3)]); p=L.get("pause",.5); au+=[a,np.zeros(int(SR*p))]; t+=d+p
    au.append(np.zeros(SR*4)); sf.write("voice.wav",np.concatenate(au),SR); json.dump(tl,open("timeline.json","w"))
TL={a:(b,c) for a,b,c in json.load(open("timeline.json"))}; TOTAL=TL[LN[-1]["id"]][1]+4; NF=int(TOTAL*FPS)
print(f"voice {TOTAL:.0f}s = {TOTAL/60:.1f} min, {sum(len(L.get('text','').split()) for L in LN)} words",flush=True)
if "--voice-only" in sys.argv: sys.exit()
SH=[]
for i,L in enumerate(LN):
    pre=2.6 if L.get("chapter") else 0; t0=0 if i==0 else TL[L["id"]][0]-pre-.25
    n=LN[i+1] if i+1<len(LN) else None; t1=TL[n["id"]][0]-(2.6 if n.get("chapter") else 0)-.25 if n else TOTAL
    if L.get("chapter"): SH.append((t0,t0+pre,"CH",L)); t0+=pre
    s=L.get("shots") or [None]
    for j,x in enumerate(s): SH.append((t0+(t1-t0)*j/len(s),t0+(t1-t0)*(j+1)/len(s),x,L))
CR={}
def credit(s):
    if s.get("label"): return s["label"]
    p=s.get("img"); 
    if not p: return ""
    c=WK+os.path.dirname(p)+"/credits.json"
    if c not in CR: CR[c]=json.load(open(c)) if os.path.exists(c) else {}
    m=CR[c].get(os.path.basename(p)); 
    return "" if not m else s.get("note","")+(m.get("text") or f"Photo: {re.sub(r'\\s+',' ',m.get('artist','?')).split(' from ')[0][:40]} / {m.get('license')} / {m.get('src','Flickr')}")
TINT={"deep":(.60,.44,.36),"night":(.74,.60,.51),"grey":None,"dark":(.76,.76,.76),"cold":(.88,.74,.66),None:(.86,.84,.82)} # BGR
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=np.clip(1.05-1.15*(((xx-W/2)/W)**2+((yy-H/2)/H)**2),0,1)[...,None]
def tint(a,t):
    if t=="grey": g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); return cv2.cvtColor((g*.72).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)[...,None]; a=a*.72+g*.28   # muted look
    return np.clip(a*np.array(TINT.get(t,TINT[None]),np.float32),0,255).astype(np.uint8)
EX=1.14
SCR=(1-.80*np.clip(np.linspace(0,3.2,370),0,1))[:,None,None].astype(np.float32)   # dark band under captions on bright pages ("scrim":true); mode "doc" = whole picture, slow push
def still(s):
    im=cv2.imread(WK+s["img"]); tw,th=int(W*EX),int(H*EX); h,w=im.shape[:2]
    if w/h<1.2:
        k=max(tw/w,th/h); bg=cv2.resize(im,None,fx=k,fy=k); y=(bg.shape[0]-th)//2; bg=cv2.GaussianBlur(bg[y:y+th,:tw],(0,0),35)*.32
        k=th*.93/h; fg=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); x=(tw-fg.shape[1])//2; y=(th-fg.shape[0])//2; bg[y:y+fg.shape[0],x:x+fg.shape[1]]=fg; a=bg.astype(np.uint8)
    else:
        k=max(tw/w,th/h); a=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); y=int((a.shape[0]-th)*s.get("focus",.5)); x=int((a.shape[1]-tw)*s.get("focus_x",.5)); a=a[y:y+th,x:x+tw]
    return (tint(a,s.get("tint")).astype(np.float32))
VX=cv2.resize(VIG,(int(W*EX),int(H*EX)))[...,None]
def move(a,s,p):
    ah,aw=a.shape[:2]; m=s.get("mode","in"); z=1.0+(.10*p if m=="in" else .10*(1-p) if m=="out" else -.115+.05*p if m=="doc" else .02); cw,ch=aw/EX/z,ah/EX/z
    cx=aw/2; 
    if m in("pan","panl"): q=p if m=="pan" else 1-p; cx=cw/2+(aw-cw)*q
    M=np.array([[cw/W,0,cx-cw/2],[0,ch/H,(ah-ch)/2]],np.float32); return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
FT={}
def ft(n):
    if n not in FT: FT[n]=ImageFont.truetype(F,n)
    return FT[n]
def text(fr,lines,size,y,color=(238,232,220),x=None,sw=4,al=1.0,right=False):
    f=ft(size); d=ImageDraw.Draw(Image.new("L",(4,4))); lh=int(size*1.35); ws=[d.textlength(l,font=f) for l in lines]; bw=int(max(ws+[1]))+2*sw+8; bh=lh*len(lines)+2*sw+8
    im=Image.new("RGBA",(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines): d.text((sw+2+((bw-2*sw-8-ws[i])/2 if x is None else 0),sw+i*lh),l,font=f,fill=color+(255,),stroke_width=sw,stroke_fill=(0,0,0,255))
    a=np.asarray(im).astype(np.float32); x0=(W-bw)//2 if x is None else (W-bw-x if right else x); y0=min(max(y,0),H-bh); A=a[...,3:]/255*al
    r=fr[y0:y0+bh,x0:x0+bw]; r[:]=r*(1-A)+a[...,2::-1]*A
def wrap(t,size,mx):
    d=ImageDraw.Draw(Image.new("L",(4,4))); out=[]
    for para in t.split("\n"):
        cur=""
        for w in para.split():
            if d.textlength((cur+" "+w).strip(),font=ft(size))<=mx: cur=(cur+" "+w).strip()
            else: out.append(cur); cur=w
        out.append(cur)
    return out
CAP=[]
for L in LN:
    if not L.get("text") or L.get("card"): continue
    a,b=TL[L["id"]]; parts=[]
    for sent in re.findall(r"[^.?!]+[.?!]+[\"']?|[^.?!]+$",L["text"]):
        w=sent.split(); 
        while len(w)>13:
            c=max([i+1 for i in range(5,min(13,len(w)-3)) if w[i].endswith((",",";",":"))] or [min(10,len(w)-4)]); parts.append(" ".join(w[:c])); w=w[c:]
        if w: parts.append(" ".join(w))
    wt=np.array([len(p)+(6 if p[-1:] in ".?!" else 2) for p in parts],float); c=np.concatenate([[0],np.cumsum(wt)])/wt.sum()*(b-a)+a
    CAP+= [(c[i],c[i+1]+(.35 if i+1==len(parts) else 0),p) for i,p in enumerate(parts)]
def part(ix,f0,f1,only=None):
    ff=None
    if only is None: ff=subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","superfast","-crf","15","-pix_fmt","yuv420p",f"part{ix}.mp4"],stdin=subprocess.PIPE)
    cur=-1; img=None; cap=None; rng=np.random.default_rng(3); G=[cv2.resize(rng.normal(0,5,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(5)]; res=[]
    for fi in (only if only is not None else range(f0,f1)):
        t=fi/FPS; si=next((i for i in range(max(cur,0),len(SH)) if SH[i][0]<=t<SH[i][1]),len(SH)-1); a,b,s,L=SH[si]
        if si!=cur:
            cur=si; img=cap=None
            if isinstance(s,dict):
                if s.get("img"): img=still(s)
                else: cap=cv2.VideoCapture(WK+s["vid"]); vf=cap.get(5); cap.set(0,(s.get("t",0)+(t-a)*s.get("rate",.8))*1000); vn=-1; vb=(t-a)
        if img is not None: fr=move(img,s,(t-a)/(b-a))
        elif cap is not None:
            want=int((t-a-vb)*s.get("rate",.8)*vf)
            while vn<want:
                ok,x=cap.read(); vn+=1
                if ok: last=x
            x=last; h,w=x.shape[:2]; cx,cy=int(w*s.get("trim",.04)),int(h*s.get("trim",.04)); x=x[cy:h-cy,cx:w-cx]; h,w=x.shape[:2]; nh=int(w*9/16); y=int((h-nh)*s.get("focus",.5)); fr=tint(cv2.resize(x[y:y+nh],(W,H),interpolation=cv2.INTER_CUBIC),s.get("tint")).astype(np.float32)
        else: fr=np.zeros((H,W,3),np.float32)
        fr=fr*VIG+G[fi%5]; e=min(1,(t-a)/.5,max(0,(b-t)/.35)); 
        fr*= .12+.88*max(0,e) if a>.1 else e
        if s=="CH":
            n,_,name=L["chapter"].partition("|"); k=int(max(0,(t-a-.5))*22); text(fr,[n],46,400,(150,30,30)[::-1] and (200,60,50)); text(fr,[name[:k] or " "],96,480)
        elif L.get("card"):
            ls=wrap(L["card"],62,1400); k=int(max(0,t-TL[L["id"]][0]+.1)*L.get("cps",19)); out=[]
            for l in ls: out.append(l[:max(k,0)] or " "); k-=len(l)
            text(fr,out,62,H//2-42*len(ls))
        c=next((c for c in CAP if c[0]<=t<c[1]),None)
        if isinstance(s,dict) and s.get("scrim"): fr[H-370:]*=SCR
        if c: text(fr,wrap(c[2],52,1560),52,H-200 if len(wrap(c[2],52,1560))<2 else H-262)
        if isinstance(s,dict):
            r=credit(s); r and text(fr,[r],20,H-38,(185,185,180),x=24,sw=2,right=True)
        if t>TOTAL-2: fr*=max(0,(TOTAL-t)/2)
        o=np.clip(fr,0,255).astype(np.uint8)
        if ff: ff.stdin.write(o.tobytes()); (fi-f0)%2400==0 and print("part",ix,fi-f0,"/",f1-f0,flush=True)
        else: res.append(o)
    if ff: ff.stdin.close(); ff.wait()
    return res
def sheet(name):
    ts=[(a+b)/2 for a,b,s,L in SH]; th=[cv2.resize(x,(384,216)) for x in part(9,0,0,[int(t*FPS) for t in ts])]
    for i,x in enumerate(th): cv2.putText(x,f"{SH[i][3]['id']} {ts[i]:.0f}s",(6,16),0,.45,(0,255,255),1)
    while len(th)%6: th.append(np.zeros((216,384,3),np.uint8))
    cv2.imwrite(name,np.vstack([np.hstack(th[i:i+6]) for i in range(0,len(th),6)])); print(name,len(ts),"shots")
def music():
    SR=44100; n=int(SR*TOTAL); t=np.arange(n,dtype=np.float32)/SR; rng=np.random.default_rng(8)
    dr=(np.sin(2*np.pi*43.65*t)+.7*np.sin(2*np.pi*44.0*t)+.35*np.sin(2*np.pi*65.4*t+np.sin(.3*t)))*(.6+.4*np.sin(2*np.pi*.031*t)); wind=sosfilt(butter(2,[180,620],btype="band",fs=SR,output="sos"),rng.standard_normal(n)).astype(np.float32); wind*= (.5+.5*np.sin(2*np.pi*.043*t+1))**2
    mel=np.zeros(n,np.float32); notes=[349.2,311.1,261.6,233.1,261.6,207.7,349.2,233.1]
    for k,s0 in enumerate(np.arange(4,TOTAL-8,5.3)):
        if (s0//60)%4==3: continue
        i=int(s0*SR); m=int(4*SR); tt=np.arange(m)/SR; f=notes[k%8]*(.5 if k%5==4 else 1); mel[i:i+m]+=(np.exp(-1.3*tt)*(np.sin(2*np.pi*f*tt)+.25*np.sin(4*np.pi*f*tt)*np.exp(-3*tt))).astype(np.float32)[:n-i]
    hit=np.zeros(n,np.float32); clk=np.zeros(n,np.float32)
    for a,b,s,L in SH:
        if s=="CH" or (L.get("hit") and abs(a-TL[L["id"]][0]+.25)<.6):
            i=int(a*SR); m=min(int(3*SR),n-i); tt=np.arange(m)/SR; hit[i:i+m]+=np.exp(-1.8*tt)*np.sin(2*np.pi*(70*tt-9*tt**2*(tt<2.2)))
        typed=(a+.5,22,len(L["chapter"].partition("|")[2])) if s=="CH" else (TL[L["id"]][0]-.1,L.get("cps",19),len(L["card"])) if L.get("card") else None
        if typed:
            for j in range(typed[2]):
                i=int((typed[0]+j/typed[1])*SR); m=600
                if 0<i<n-m: clk[i:i+m]=rng.standard_normal(m)*np.exp(-np.linspace(0,9,m))*(.6+.4*rng.random())
    ir=(np.exp(-np.linspace(0,6,int(2.5*SR)))*rng.standard_normal(int(2.5*SR))).astype(np.float32); ir/=np.sqrt((ir**2).sum()); mel=.6*mel+.6*fftconvolve(mel,ir)[:n]
    bed=.20*dr/2+.10*wind/np.abs(wind).max()+.12*mel/np.abs(mel).max()+.5*hit+.05*clk
    bed*=np.clip(t/2,0,1)*np.clip((TOTAL-t)/3,0,1); wavfile.write("bed.wav",SR,np.clip(bed,-1,1).astype(np.float32))
if "--sheet" in sys.argv: sheet("sheet_shots.jpg"); sys.exit()
if __name__=="__main__":
    if not os.path.exists("frames.mp4") or "--rerender" in sys.argv:
        mid=next(a for a,b,s,L in SH if a*FPS>NF/2); mid=int(np.ceil(mid*FPS)); P=[mp.Process(target=part,args=(0,0,mid)),mp.Process(target=part,args=(1,mid,NF))]; [p.start() for p in P]; [p.join() for p in P]
        assert all(p.exitcode==0 for p in P); open("l.txt","w").write("file part0.mp4\nfile part1.mp4\n"); subprocess.run("ffmpeg -loglevel error -y -f concat -i l.txt -c copy frames.mp4",shell=True,check=True); os.remove("part0.mp4"); os.remove("part1.mp4")
    music(); fin=f"CP_STORY_{ID}.mp4"; vb=int(min(5000,(92e6*8/TOTAL-135000)/1000))
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i","voice.wav","-i","bed.wav","-filter_complex","[0:a]loudnorm=I=-17:TP=-2[v];[1:a]volume=0.55[b];[v][b]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.85[a]","-map","[a]","-t",str(TOTAL),"-ac","2","-ar","48000","mix.wav"],check=True)
    for ps in (1,2):
        if ps==1 and os.path.exists("pl-0.log.mbtree") and os.path.getmtime("pl-0.log.mbtree")>os.path.getmtime("frames.mp4"): continue   # pass 1 already done (resume after a cut-off run)
        subprocess.run(["ffmpeg","-loglevel","error","-y","-i","frames.mp4","-i","mix.wav","-c:v","libx264","-preset","veryfast" if ps==1 else "fast","-b:v",f"{vb}k","-maxrate",f"{vb*3}k","-bufsize",f"{vb*6}k","-pix_fmt","yuv420p","-pass",str(ps),"-passlogfile","pl"]+(["-an","-f","mp4","/dev/null"] if ps==1 else ["-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",fin]),check=True)
    print("DONE",fin,os.path.getsize(fin)//10**6,"MB",round(TOTAL,1),"s")
