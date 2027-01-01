"""Highlighted 16:9 crops of case-file pages, found by their own text layer (fuzzy word match)."""
import subprocess,re,html,cv2,json,os,difflib,numpy as np
S='/home/claude/partner/wk/soc_src/'; O='/home/claude/partner/wk/so_doc/'; os.makedirs(O,exist_ok=True)
BB="Real Air Force case file, Project Blue Book, 1964, page {p} of 168 (public domain){h}"; FB="Real FBI file, May 8, 1964 (public domain){h}"; CI="'The Investigation of UFO's', Studies in Intelligence, CIA (public domain){h}"
PDF=dict(b='bb.pdf',f='fbi_bv.pdf',c='cia.pdf'); LAB=dict(b=BB,f=FB,c=CI); C={}
def words(k,p):
    if (k,p) not in C:
        t=subprocess.run(['pdftotext','-bbox','-f',str(p),'-l',str(p),S+PDF[k],'-'],capture_output=True,text=True).stdout
        W,H=map(float,re.search(r'page width="([\d.]+)" height="([\d.]+)"',t).groups())
        ws=[(html.unescape(m[4]),float(m[0])/W,float(m[1])/H,float(m[2])/W,float(m[3])/H) for m in re.findall(r'xMin="([\d.-]+)" yMin="([\d.-]+)" xMax="([\d.-]+)" yMax="([\d.-]+)">(.*?)</word>',t)]
        subprocess.run(['pdftoppm','-r','170','-f',str(p),'-l',str(p),'-jpeg','-singlefile',S+PDF[k],'/tmp/pgx'],stderr=subprocess.DEVNULL); C[(k,p)]=(ws,cv2.imread('/tmp/pgx.jpg'))
    return C[(k,p)]
n=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
def find(ws,ph):
    q=[n(x) for x in ph.split()]; best=(0,0); a=[n(w[0]) for w in ws]
    for i in range(len(a)-len(q)+1):
        r=sum(difflib.SequenceMatcher(None,a[i+j],q[j]).ratio() for j in range(len(q)))/len(q)
        if r>best[0]: best=(r,i)
    return best[0],ws[best[1]:best[1]+len(q)]
cr={}
def crop(name,k,p,phr=(),width=.9,cx=None,cy=None,x0=None,y0=None,dy=-.02):
    ws,im=words(k,p); a=im.astype(np.float32); h,w=a.shape[:2]; ys=[];xs=[]
    for ph in phr:
        r,m=find(ws,ph); print(name,round(r,2),' '.join(x[0] for x in m))
        ln=[]
        for x in m:
            if ln and abs(ln[-1][1]-x[2])<.008: ln[-1]=[ln[-1][0],min(ln[-1][1],x[2]),x[3],max(ln[-1][3],x[4])]
            else: ln.append([x[1],x[2],x[3],x[4]])
        for l,t,rr,b in ln:
            a[int((t-.003)*h):int((b+.003)*h),int((l-.006)*w):int((rr+.006)*w)]*=np.array([.35,.86,1.0],np.float32); ys+=[t,b]; xs+=[l,rr]
    cw=width*w; ch=cw*9/16
    X=(x0*w if x0 is not None else (cx or ((min(xs)+max(xs))/2 if xs else .5))*w-cw/2); Y=(y0*h if y0 is not None else (cy or ((min(ys)+max(ys))/2+ -dy if ys else .5))*h-ch/2)
    X=int(min(max(X,0),w-cw)); Y=int(min(max(Y,0),max(h-ch,0))); c=a[Y:int(Y+ch),X:int(X+cw)]
    cv2.imwrite(O+name+'.jpg',cv2.resize(c,(2200,1238),interpolation=cv2.INTER_CUBIC),[1,92]); cr[name+'.jpg']={"text":LAB[k].format(p=p,h='. Highlight added' if phr else '')}
if __name__=="__main__":
    crop('fbihead','f',2,(),x0=.04,y0=.0,width=.92)
    crop('fbisite','f',2,("four indentations",),.9)
    crop('dents','f',3,("approximately sixteen by six inches","two inches deep"),.9)
    crop('jarlid','f',3,("as if a jar lid had gently been pushed into the sand",),.9)
    crop('fantasy','f',2,("not given to fantasy","sober"),.9)
    crop('flame','f',9,("heard a roar and saw a flame","bluish and sort of orange"),.9)
    crop('cover','f',11,("two people in white coveralls",),.9)
    crop('startled','f',11,("One of these persons seemed to turn and look straight at my car and seemed startled",),.9)
    crop('kids','f',12,("small adults or large kids",),.9)
    crop('thumps','f',12,("two or three loud thumps",),.9)
    crop('notseen','f',12,("The persons were not seen when I got up to the scene area",),.9,dy=.0)
    crop('balloon','f',15,("looks like a balloon",),.9)
    crop('silence','f',15,("Then there was complete","silence about the object"),.9,cy=.25)
    crop('fbi2p','f',11,("I thought it was an accident I saw the two persons",),.8)
    crop('fbi2pw','f',11,(),1.0,cy=.36)
    crop('card','b',103,(),.96,cx=.5,cy=.38)
    crop('cardlm','b',103,("Initially believed to be observation of Lunar module type",),.62)
    crop('cardno','b',103,("Effort to date cannot place vehicle at site",),.62)
    crop('carduni','b',103,("UNIDENTIFIED pending additional data",),.5)
    crop('report','b',24,("one or two figures in coveralls",),.95)
    crop('cold','b',24,("The brush was cold to the touch",),.9)
    crop('white','b',68,("Letters concerning status of the Lunar Module programs have been written to 15 industrial organizations",),.9)
    crop('tourist','b',68,("Efforts to locate the unidentified tourist",),.9)
    crop('faa','b',68,("requesting any information relative to identification of a firm using the marking",),.9)
    crop('map1','b',115,(),1.0,y0=.0)
    crop('map2','b',116,(),1.0,y0=.0)
    crop('priest','b',135,("whether he should speak to the priest first",),.9)
    crop('honest','b',134,("is basically sincere honest and reliable","He would not be capable of contriving a complex hoax"),.9)
    crop('wind','b',110,("the wind was from the south and the object went","object went west"),.9)
    crop('ciahead','c',1,(),1.0,y0=.0)
    crop('best','c',18,("This is the best-documented case on record",),1.0)
    crop('nodoubt','c',18,("There is no doubt that Lonnie Zamora saw an object",),1.0)
    crop('radar','c',18,("had been closed down for the day at 1600 hours",),1.0)
    crop('ciadots','c',17,("much attention to . . . the two legs",),.95)
    crop('ciadots2','c',17,("attention to . . . the two",),.55)
    crop('unsolved','c',18,("Unsolved",),1.0)
    crop('ciarep','c',15,("Policeman's Report",),1.0)
    crop('space','c',19,(),1.0,y0=.0)
    crop('inv8','b',8,("him the design was an inverted",),.55)
    crop('inv137','b',137,("the inverted V insignia on it",),.9)
    crop('hoping','b',132,("me to be hoping that I could tell them that this had been a secret",),.9)
    crop('devil','b',132,("What's the matter, Lonnie; you look like you've seen the devil","Well, maybe I have"),.82,dy=.03)
    crop('ravine','b',132,("luctant to go down into the small ravine and asked that Chaves",),.82,dy=.03)
    crop('contra','b',132,("a few minor contradictions as",),.9,dy=.03)
    crop('ins13','f',13,("red lettering of some type",),.9)
    crop('f167','b',167,("MARKINGS WAS FALSE",),.9)
    def man(name,k,p,box,hl=()):
        ws,im=words(k,p); a=im.astype(np.float32); h,w=a.shape[:2]
        for l,t,r,b in hl: a[int(t*h):int(b*h),int(l*w):int(r*w)]*=np.array([.35,.86,1.0],np.float32)
        l,t,r=box; cw=(r-l)*w; c=a[int(t*h):int(t*h+cw*9/16),int(l*w):int(r*w)]; cv2.imwrite(O+name+'.jpg',np.clip(cv2.resize(c,(2200,int(2200*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_CUBIC),0,255).astype(np.uint8),[1,92]); cr[name+'.jpg']={"text":LAB[k].format(p=p,h='. Highlight added' if hl else '')}
    man('white','b',68,(.06,.13,.94),[(.13,.300,.80,.327)]); man('tourist','b',68,(.06,.20,.94),[(.16,.393,.84,.418)]); man('faa','b',68,(.06,.03,.94),[(.13,.197,.87,.238)])
    ws,im=words('b',103); a=find(ws,"Initially believed to be observation")[1]; b=find(ws,"Effort to date cannot place vehicle")[1]; t0,t1=a[0][2],b[0][2]; lh=(t1-t0)/2; L0=min(x[1] for x in a); R0=max(x[3] for x in a)
    wd=.62; y=(t0+lh)-wd*.5625*im.shape[1]/im.shape[0]/2; man('cardlm','b',103,(1-wd,y,1.0),[(L0-.006,t0-.004,R0+.006,t0+lh-.003),(L0-.006,t0+lh-.002,R0-.01,t0+2*lh-.004)])
    man('fbi2p','f',11,(.07,.315,.95),[(.642,.457,.860,.479),(.135,.487,.572,.509)])
    man('draw','b',123,(.0,.0,1.0)); man('drawq','b',123,(.0,.18,1.0)); man('drawz','b',123,(.25,.245,.65)); man('sk118','b',118,(.0,.0,1.0)); man('sk117','b',117,(.0,.05,1.0)); man('fp122','b',122,(.28,.28,1.0)); man('fp120','b',120,(.3,.0,1.0))
    man('head30','b',30,(.0,.08,1.0)); man('head161','b',161,(.05,.02,.75)); man('head149','b',149,(.0,.0,1.0)); man('head7','b',7,(.0,.05,.75)); man('head10','b',10,(.0,.03,1.0)); man('head15','b',15,(.05,.05,.95)); man('head18','b',18,(.0,.0,1.0))
    man('tech30','b',30,(.0,.20,.97))
    PH='/home/claude/partner/wk/soc_src/big/ph-%02d.jpg'
    R=dict(pX=(9,.040,.045,.445,.355),pstone=(9,.525,.070,.935,.378),pthree=(9,.055,.493,.462,.800),pcar=(9,.568,.465,.940,.770),pdoor=(9,.037,.917,.445,1.225),pdoor2=(9,.567,.915,.948,1.222),pbush=(8,.128,.048,.440,.446),psoc=(8,.075,.503,.480,.808),parms=(8,.545,.508,.948,.815),phand=(8,.135,.880,.447,1.280),pcrouch=(8,.525,.985,.930,1.235))
    def photo(name,pg,x0,y0,x1,y1,hh=None):
        a=cv2.imread(PH%pg); h,w=a.shape[:2]; f=w if hh is None else h; c=a[int(y0*f):int(y1*f),int(x0*w):int(x1*w)]; k=2000/c.shape[1]; c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); cv2.imwrite(O+name+'.jpg',c,[1,92])
        cr[name+'.jpg']={"text":"Real photo from the Air Force case file, Socorro, 1964 (Project Blue Book, public domain)"}
    for k,v in R.items(): photo(k,*v)
    for k,v in dict(s2=(2,.262,.10,.956,.925),s4=(4,.264,.20,.96,.895),s5=(5,.264,.17,.964,.90),s6=(6,.085,.04,.90,.73),s18=(18,.275,.10,.968,.91),d11=(11,.155,.655,.80,.965),d11t=(11,.21,.035,.69,.275),b13=(13,.185,.055,.83,.385),d13=(13,.175,.465,.835,.79),d17=(17,.16,.06,.80,.375),f19=(19,.27,.08,.965,.89),d20=(20,.265,.11,.955,.90),b22=(22,.27,.065,.965,.88),d23=(23,.27,.10,.965,.92)).items(): photo(k,*v,hh=1)
    from PIL import Image,ImageDraw,ImageFont
    F=lambda z:ImageFont.truetype('/home/claude/partner/fonts/SpecialElite.ttf',z); rng=np.random.default_rng(1)
    im=Image.fromarray((np.clip(np.full((1238,2200,3),(24,25,28),float)+rng.normal(0,3,(1238,2200,1)),0,255)).astype('uint8')); d=ImageDraw.Draw(im); red=(206,52,42)
    cx=660; d.arc([cx-190,290,cx+190,700],180,360,fill=red,width=26); d.line([(cx,390),(cx,690)],fill=red,width=26); d.line([(cx,385),(cx-90,510)],fill=red,width=26); d.line([(cx,385),(cx+90,510)],fill=red,width=26); d.line([(cx-180,760),(cx+180,760)],fill=red,width=26)
    cx=1540; d.line([(cx,290),(cx-210,770)],fill=red,width=26); d.line([(cx,290),(cx+210,770)],fill=red,width=26)
    for y in (460,580,700): d.line([(cx-210,y),(cx+210,y)],fill=red,width=22)
    for x,t in ((660,'Signed by Zamora'),(1540,'In the newspapers')): d.text((x-d.textlength(t,font=F(66))/2,170),t,font=F(66),fill=(232,226,212))
    im.save(O+'both.jpg',quality=93); cr['both.jpg']={"text":"Our drawing of the two descriptions, not a photo"}
    json.dump(cr,open(O+'credits.json','w'),indent=1)
