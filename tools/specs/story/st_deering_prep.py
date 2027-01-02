import cv2,json,numpy as np
W='/home/claude/partner/wk/'; L=W+'de_loc/'; cr=json.load(open(L+'credits.json')); R=cv2.imread
def c(n,out,x0,y0,x1,y1,up=2.1):
    a=R(L+n+'.jpg'); h,w=a.shape[:2]; a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]; k=max(1,2200/a.shape[1]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(L+out+'.jpg',a,[1,92]); cr[out+'.jpg']=dict(cr[n+'.jpg'])
def t(n,out,m=.03,**k): c(n,out,m,m,1-m,1-m)
c('rio1','x_rio1',.09,.08,.495,.80); c('rio2','x_rio2',.10,.08,.49,.80); c('rio3','x_rio3',.10,.08,.48,.80)
c('cop1','x_cop1',.09,.08,.49,.80); c('cop2','x_cop2',.09,.08,.49,.80)
c('launch','x_launch',.03,.05,.97,.95); c('palmer','x_palmer',.04,.05,.96,.92); c('palmercoal','x_pcoal',.05,.06,.93,.93); c('coalpier','x_coalp',.04,.05,.95,.93); c('sixmast','x_six',.04,.03,.96,.58)
c('portland','x_port',.04,.06,.96,.95); c('lsny','x_lsny',.04,.05,.95,.94); c('lsboston','x_lsb',.04,.06,.95,.94); c('lsdock','x_lsd',.10,.07,.93,.92); c('oldsch','x_old',.05,.07,.95,.93)
c('swn','x_swn',.03,.04,.97,.95); c('hat2','x_hat2',.04,.05,.93,.95); c('hatkeep','x_hk',.03,.06,.93,.94); c('hatwatch','x_hw',.05,.05,.97,.94); c('bridget','x_brid',.03,.03,.97,.95); c('fishsch','x_fish',.03,.03,.97,.95); c('eightb','x_8b',.19,.14,.81,.80); c('loyal','x_loy',.06,.07,.94,.86)
c('vera1','x_v1',.04,.05,.96,.94); c('vera2','x_v2',.04,.05,.96,.94)
json.dump(cr,open(L+'credits.json','w'),indent=1)
def frame(src,out,w,crop=None,border=14):
    a=R(W+'de_real/'+src)
    if crop: h0,w0=a.shape[:2]; a=a[int(crop[1]*h0):int(crop[3]*h0),int(crop[0]*w0):int(crop[2]*w0)]
    a=cv2.fastNlMeansDenoisingColored(a,None,4,4,5,15); k=w/a.shape[1]; a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(a,(0,0),3); a=cv2.addWeighted(a,1.5,b,-.5,0)
    a=cv2.copyMakeBorder(a,border,border,border,border,cv2.BORDER_CONSTANT,value=(215,225,230)); C=np.zeros((1237,2200,3),np.float32); C[:]=(20,22,24); C+=np.random.default_rng(2).normal(0,3,(1237,2200,1)); h,w=a.shape[:2]; y=(1237-h)//2-70; y=max(y,12) if out!='deer_close' else 60; x=(2200-w)//2; C[y:y+h,x:x+w]=a[:1237-y]; cv2.imwrite(W+'de_real/'+out+'.jpg',np.clip(C,0,255).astype('uint8'),[1,94])
frame('hoover_deering.jpg','deer_full',1640); frame('hoover_deering.jpg','deer_close',1130,(.34,.06,.82,.66)); frame('hoover_deering.jpg','deer_wide',1900)
frame('nps_remains.jpg','remains',1150)
g="The Carroll A. Deering, seen from the lightship, January 1921. U.S. Coast Guard / National Archives (public domain)"
json.dump({'deer_full.jpg':{"text":g},'deer_close.jpg':{"text":g},'deer_wide.jpg':{"text":g},'remains.jpg':{"text":"What was left of the Deering on the beach. National Park Service"}},open(W+'de_real/credits.json','w'),indent=1)
# old map crops: de_np fixes
