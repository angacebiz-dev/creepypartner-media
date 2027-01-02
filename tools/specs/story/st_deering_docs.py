"""Highlighted newspaper crops for st_deering. Pages: Library of Congress, Chronicling America (public domain), jp2 + ALTO xml in /home/claude/research/deer/np."""
import cv2,json,re,os,sys,difflib,numpy as np,xml.etree.ElementTree as ET
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
D='/home/claude/research/deer/np/'; O='/home/claude/partner/wk/de_np/'; os.makedirs(O,exist_ok=True); P={}; cr={}
def page(n):
    if n not in P:
        im=np.asarray(Image.open(D+n+'.jp2').convert('L')); r=ET.parse(D+n+'.xml').getroot(); pg=next(e for e in r.iter() if e.tag.endswith('}Page') or e.tag=='Page'); k=im.shape[1]/float(pg.get('WIDTH')); W=[]
        for e in r.iter():
            if e.tag.split('}')[-1]=='String': W.append((re.sub(r'\W','',e.get('CONTENT','')).lower(),float(e.get('HPOS'))*k,float(e.get('VPOS'))*k,float(e.get('WIDTH'))*k,float(e.get('HEIGHT'))*k))
        P[n]=(im,W)
    return P[n]
def find(n,ph):
    im,W=page(n); q=[re.sub(r'\W','',x).lower() for x in ph.split()]; best=(0,0); L=[w[0] for w in W]
    for i in range(len(L)-len(q)+1):
        s=sum(1 if a==b else .6*(difflib.SequenceMatcher(None,a,b).ratio()>.7) for a,b in zip(q,L[i:i+len(q)]))/len(q)
        if s>best[0]: best=(s,i)
    return best[0],W[best[1]:best[1]+len(q)]
def crop(out,n,ph,w,text,up=.45,hl=True,dx=0,dy=0,box=None,hls=()):
    im,_=page(n); a=np.repeat(im[...,None],3,2).astype(np.float32); s,B=find(n,ph) if ph else (1,[])
    for p in ((ph,)+tuple(hls) if hl and ph else hls):
        rows={}; 
        for b in find(n,p)[1]: rows.setdefault(round(b[2]/25),[]).append(b)
        done=[]
        for b in find(n,p)[1]:
            x,y,ww,h=int(b[1]),int(b[2]),int(b[3]),int(b[4]); a[y-4:y+h+5,x-5:x+ww+14]=np.minimum(a[y-4:y+h+5,x-5:x+ww+14],1e9)
            m=np.zeros(a.shape[:2],bool) if False else None; done.append((x-5,y-4,x+ww+14,y+h+5))
        msk=np.zeros(im.shape,bool)
        for x0,y0,x1,y1 in done: msk[y0:y1,x0:x1]=True
        a[msk]*=np.array([.35,.86,1.],np.float32)
    if box: x0,y0,w=box
    else: cx=np.mean([b[1]+b[3]/2 for b in B]); cy=np.mean([b[2] for b in B]); x0=cx-w/2+dx; y0=cy-w*9/16*up+dy
    h=w*9/16; x0=int(min(max(x0,0),im.shape[1]-w)); y0=int(min(max(y0,0),im.shape[0]-h)); c=a[y0:y0+int(h),x0:x0+int(w)]
    cv2.imwrite(O+out+'.jpg',cv2.resize(np.clip(c,0,255).astype('uint8'),(2200,1237),interpolation=cv2.INTER_AREA if w>2200 else cv2.INTER_CUBIC),[1,92]); cr[out+'.jpg']={"text":text+" (Library of Congress, public domain)"+(". Highlight added" if hl and ph or hls else "")}; print(out,round(s,2),x0,y0,w,flush=True)
if __name__=="__main__":
    H="The Washington Herald, Feb. 3, 1921"
    crop('wh_gulls','wh0203','Gulls Follow Ship of Ghosts',1500,H,up=.25)
    crop('wh_parrot','wh0203','Pet Parrot Only Living Creature on Board Derelict Craft',1300,H,up=.3)
    crop('her_joke','her0826',"PIRATE RAID ON THE DEERING TURNS OUT A HERMIT'S JOKE",2600,"New York Herald, Aug. 26, 1921",up=.3,hl=False)
    crop('her_swamp','her0826','took to his heels',1300,"New York Herald, Aug. 26, 1921",up=.45)
    crop('stl','stl0626','GIRL WHO STARTED PROBE OF MISSING SHIPS AND LOST VESSEL',2600,"East St. Louis Daily Journal, June 26, 1921",up=.1,hl=False,dx=0)
    crop('ri','ri0701','THINKS PIRATES SEIZED SHIP',2000,"Rock Island Argus, July 1, 1921",up=.1,hl=False)
    crop('idt','idt0624',"Postal Card Only Clew to 'Vanishing Ships'",3000,"Indiana Daily Times, June 24, 1921",up=.15,hl=False)
    crop('wt_foul','wt0621','There is every suspicion that the American schooner',1400,"The Washington Times, June 21, 1921",up=.4)
    crop('wt_head','wt0621','State Dept Says Carroll A Deering Was Looted Before Crew',2200,"The Washington Times, June 21, 1921",up=.5)
    crop('her_not','her0622','man on board other than the captain',1300,"New York Herald, June 22, 1921",up=.45)
    crop('her_noresp','her0622','no response to his efforts was received',1300,"New York Herald, June 22, 1921",up=.5)
    crop('ind_nomys','c0701','There is no mystery at all in the disappearance of the crew',1900,"The Independent, Elizabeth City, N.C., July 1, 1921",up=.45)
    crop('ind_sails','c0701','showed beyond argument that the ship was manned when she struck',1300,"The Independent, Elizabeth City, N.C., July 1, 1921",up=.42)
    crop('ind_gray','c0902','GRAY IS AUTHOR OF BOTTLE NOTE',1900,"The Independent, Elizabeth City, N.C., Sept. 2, 1921",up=.25,hl=False)
    crop('ind_job','c0902','in the hope that he might create a vacancy',1300,"The Independent, Elizabeth City, N.C., Sept. 2, 1921",up=.45)
    crop('es_note','es0426','captured by an oil burning boat',1750,"The Evening Star, Washington, April 26, 1921",up=.45,dx=160)
    crop('es_mut','es0204','CREW OF PHANTOM SHIP BELIEVED MUTINEERS',1250,"The Evening Star, Washington, Feb. 4, 1921",up=.25,hl=False)
    crop('wt_bottle','wt0424','BOTTLE NOTE TELLS FATE OF SHIP CREW',1900,"The Washington Times, April 24, 1921",up=.3,hl=False)
    crop('wt_terms','wt0424','Gray refuses to make known the contents of the note',1300,"The Washington Times, April 24, 1921",up=.45)
    crop('ken_unan','ken0622','They unanimously agreed that',1300,"Daily Kennebec Journal, Augusta, Maine, June 22, 1921",up=.45)
    crop('ken_head','ken0622','Pirates on High Seas Looting Our Ships',1900,"Daily Kennebec Journal, Augusta, Maine, June 22, 1921",up=.3,hl=False)
    crop('bir','bir0307','No hand tended her wheel',1300,"Birmingham Age-Herald, March 7, 1921",up=.45)
    crop('her_mystery','her0622','always would remain a mystery',1300,"New York Herald, June 22, 1921",up=.5)
    crop('ri_lamp','ri0701','keeps a lamp burning in the window',1200,"Rock Island Argus, July 1, 1921",up=.5)
    crop('her_low','her0622','crew was lost in lowering the',1300,"New York Herald, June 22, 1921",up=.45)
    crop('bir_head','bir0307','Grim Spectre Piloted This Ghostship of Diamond Shoals',1700,"Birmingham Age-Herald, March 7, 1921",up=.3,hl=False)
    crop('ken_senator','ken0622','seized the vessels and carried them off to Russia',1300,"Daily Kennebec Journal, Augusta, Maine, June 22, 1921",up=.3)
    crop('her_law','her0826','Gray will not be prosecuted',1200,"New York Herald, Aug. 26, 1921",up=.45)
    json.dump(cr,open(O+'credits.json','w'),indent=1)
