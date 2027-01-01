import cv2,sys,numpy as np
f,step,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]; s0=float(sys.argv[4]) if len(sys.argv)>4 else 0; s1=float(sys.argv[5]) if len(sys.argv)>5 else 1e9
c=cv2.VideoCapture(f); d=c.get(7)/c.get(5); t=s0; th=[]
while t<min(d,s1):
    c.set(0,t*1000); ok,im=c.read()
    if ok: im=cv2.resize(im,(190,142)); cv2.putText(im,f"{t:.0f}",(3,14),0,.5,(0,255,255),1); th.append(im)
    t+=step
while len(th)%10: th.append(np.zeros((142,190,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(th[i:i+10]) for i in range(0,len(th),10)]),[1,85]); print(f,d,len(th))
