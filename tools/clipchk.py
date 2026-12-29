"""Check every film clip of a story spec at 5 points (cuts, faces, crash scenes) BEFORE rendering: python3 clipchk.py st_<dir> out.jpg"""
import json,cv2,sys,numpy as np
W='/home/claude/partner/wk/'; S=json.load(open(W+sys.argv[1]+'/spec.json'))['lines']; TL={a:(b,c) for a,b,c in json.load(open(W+sys.argv[1]+'/timeline.json'))}
th=[]
for i,L in enumerate(S):
    pre=2.6 if L.get('chapter') else 0; t0=0 if i==0 else TL[L['id']][0]-.25; n=S[i+1] if i+1<len(S) else None
    t1=TL[n['id']][0]-(2.6 if n.get('chapter') else 0)-.25 if n else TL[L['id']][1]+4; s=L.get('shots') or []
    for j,x in enumerate(s):
        if 'vid' not in x: continue
        d=(t1-t0)/len(s)*x.get('rate',.8); c=cv2.VideoCapture(W+x['vid'])
        for f in (0,d/4,d/2,d*.75,d):
            c.set(0,(x['t']+f)*1000); ok,im=c.read(); im=cv2.resize(im,(220,165)); cv2.putText(im,f"{L['id']} {x['vid'][4:9]} {x['t']+f:.0f}",(3,14),0,.45,(0,255,255),1); th.append(im)
while len(th)%10: th.append(np.zeros((165,220,3),np.uint8))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(th[i:i+10]) for i in range(0,len(th),10)]),[1,88])
