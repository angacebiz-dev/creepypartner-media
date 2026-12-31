"""Page crops with highlights for st_flannan. Sources (all public domain, archive.org / Library of Congress): Talbot, Lightships and Lighthouses, 1913 (lightshipslighth00talb leaves 154,156,162,425); Gibson, Fires, 1912 (firesgibson00gibs 49-52); Harvie-Brown & Buckley 1888 (bub_gb_fkfPAAAAMAAJ 46,49,50); Deseret Evening News Mar 16 1901 p18 (sn83045555)"""
import cv2,json,numpy as np
D='/home/claude/research/doc/'; O='/home/claude/partner/wk/fl_doc/'; cr={}
def put(n,a,box,hl=(),text='',pad=None,w=2200):
    a=a.astype(np.float32).copy()
    if a.ndim==2: a=cv2.merge([a]*3)
    for (l,t,r,b) in hl: a[int(t):int(b),int(l):int(r)]*=np.array([.35,.86,1.],np.float32)
    x0,y0,x1,y1=[int(v) for v in box]; c=a[max(y0,0):y1,x0:x1]
    if pad: H=int((x1-x0)*9/16); q=np.empty((H,x1-x0,3),np.float32); q[:]=np.median(c[-30:],axis=(0,1)); q+=np.random.default_rng(1).normal(0,3,(H,x1-x0,1)); q[pad:pad+c.shape[0]]=c; c=q
    cv2.imwrite(O+n+'.jpg',cv2.resize(np.clip(c,0,255).astype('uint8'),(w,int(w*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_CUBIC),[1,92]); cr[n+'.jpg']={"text":text+('. Highlight added' if hl else '')}
R=cv2.imread
b88="From 'A Vertebrate Fauna of the Outer Hebrides', 1888 (public domain, archive.org)"; tal="From 'Lightships and Lighthouses', F. A. Talbot, 1913 (public domain, archive.org)"; fi="W. W. Gibson, 'Flannan Isle', in 'Fires', 1912 (public domain, archive.org)"; des="Deseret Evening News, March 16, 1901 (Library of Congress, public domain)"
h=R(D+'H46.jpg'); put('hb_land',h,(250,950,2050,1962),[(320,1194,1942,1258),(320,1260,1838,1326)],b88)
m=np.hstack([cv2.resize(R(D+f'H{p}.jpg'),(1250,1736),interpolation=cv2.INTER_AREA) for p in(49,50)]); put('map',m,(170,200,2330,1415),(),"The Flannan Isles, 1888. "+b88)
e=R(D+'H50.jpg'); put('map_mor',e,(300,480,1640,1234),(),"The biggest island, Eilean Mor, 1888. "+b88); put('map_prof',e,(60,2230,2010,2850),(),"The islands from the sea, drawn in 1888. "+b88,pad=230)
n=cv2.imread(D+'des_full.jpg',0); N=lambda *b:(3520+b[0],360+b[1],3520+b[2],360+b[3])
put('des_head',n,N(0,10,1190,680),(),des); put('des_pic',n,N(50,190,1165,817),(),"Newspaper drawing, 1901. "+des)
put('des_horse',n,N(0,880,1190,1549),[N(505,1050,1150,1090),N(28,1086,1055,1126)],des); put('des_trag',n,N(0,1060,1190,1729),[N(75,1118,930,1152),N(25,1186,1105,1226)],des)
p=R(D+'T162r.jpg'); k=3174/1500; K=lambda *b:tuple(v*k for v in b)
put('pl_full',p,K(290,72,1335,660),(),"The Flannan lighthouse. "+tal); put('pl_men',p,K(640,395,1060,631),(),"The Flannan lighthouse; men not named. "+tal); put('pl_lamp',p,K(560,95,960,320),(),"The Flannan lighthouse. "+tal)
put('pl_cap',p,K(560,772,1300,885),[K(990,834,1280,857),K(583,856,1010,877)],tal,pad=300)
f=3.065; F=lambda x0,y0,x1,y1:(x0*f,y0*f,x1*f,y1*f); P=[cv2.imread(D+f'fire_{i}.jpg') for i in(49,50,51,52)]
put('po_title',P[0],F(0,205,499,486),(),fi); put('po_table',P[2],F(0,140,499,421),[F(54,183,355,220),F(54,225,342,242)],fi); put('po_chair',P[2],F(0,235,499,516),[F(54,332,308,370)],fi); put('po_end',P[3],F(0,560,499,841),[F(87,697,340,737)],fi)
t=R(D+'T425.jpg'); g=1898/1196; G=lambda *b:tuple(v*g for v in b); put('ta_acc',t,G(0,1400,1060,1996),[G(772,1518,1006,1560),G(26,1562,545,1604)],tal)
t=R(D+'T156.jpg'); put('ta_door',t,G(120,900,1196,1505),[G(622,1118,1170,1161),G(192,1163,1050,1206)],tal)
t=cv2.rotate(R(D+'T154.jpg'),cv2.ROTATE_90_CLOCKWISE); put('unst2',t,(1125,200,2125,762),(),"The North Unst light, Scotland. "+tal); cv2.imwrite(D+'v4.jpg',cv2.resize(t,None,fx=.4,fy=.4)); put('unst',t,(370,262,2725,1587),(),"The North Unst light, Scotland. "+tal)
json.dump(cr,open(O+'credits.json','w'),indent=1)
