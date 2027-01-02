import cv2,sys,numpy as np
f=sys.argv[1]; out=sys.argv[2]; step=float(sys.argv[3]); R=[tuple(map(float,x.split('-'))) for x in sys.argv[4:]]
c=cv2.VideoCapture('/home/claude/partner/wk/vid/'+f+'.mp4'); th=[]
for a,b in R:
    t=a
    while t<b:
        c.set(0,t*1000); ok,im=c.read()
        if ok: im=cv2.resize(im,(190,142)); cv2.putText(im,f"{t:.0f}",(3,14),0,.5,(0,255,255),1); th.append(im)
        t+=step
while len(th)%10: th.append(np.zeros((142,190,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(th[i:i+10]) for i in range(0,len(th),10)]),[1,82]); print(len(th))
