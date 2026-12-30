import numpy as np,json,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;T=80.1;n=int(SR*T);t=np.arange(n)/SR;r=np.random.default_rng(3);tl=json.load(open('tl.json'));S={x[0]:x[1] for x in tl}
def add(b,s,a):
    i=int(s*SR);m=min(len(a),n-i)
    if m>0:b[i:i+m]+=a[:m]
dr=np.sin(2*np.pi*36.7*t)+.6*np.sin(2*np.pi*36.95*t)+.35*np.sin(2*np.pi*55*t+.8*np.sin(.21*t))+.18*np.sin(2*np.pi*73.4*t+.6*np.sin(.13*t))
dr*=.65+.35*np.sin(2*np.pi*.045*t)
st=sum(np.sin(2*np.pi*f*t+2.2*np.sin(2*np.pi*.11*t+f)) for f in(293.7,311.1,440.0,466.2));st*=np.interp(t,[0,18,24,30,42,50,51,62,70,75,80],[0,.0,.25,.5,.35,1,.1,.25,.6,.9,0])
w=sosfilt(butter(2,[150,700],btype='band',fs=SR,output='sos'),r.standard_normal(n));w/=abs(w).max();w*=.5+.5*np.sin(2*np.pi*.05*t)
p=np.zeros(n);tk=np.zeros(n);h=np.zeros(n)
m=int(3.5*SR);q=np.arange(m)/SR
for k,s in enumerate(np.arange(1.0,72,1.5)):
    f=[146.8,220,174.6,164.8,146.8,220,233.1,164.8][k%8]*(1 if k%16<8 else .5)
    if S['H']-.5<s<S['I'] or S['J']+4<s<S['K']-.3: continue
    add(p,s,np.exp(-1.9*q)*(np.sin(2*np.pi*f*q)+.35*np.sin(4*np.pi*f*q)*np.exp(-3*q)+.12*np.sin(6*np.pi*f*q)*np.exp(-6*q))*(.8 if k%4 else 1))
for s in np.arange(S['C'],S['J']+4.4,1.0):
    b=int(.03*SR);c=sosfilt(butter(2,[1800,5200],btype='band',fs=SR,output='sos'),r.standard_normal(b))*np.exp(-np.linspace(0,9,b));add(tk,s,c*(.7 if int(s)%2 else 1))
def boom(s,a=1):
    q=np.arange(int(4*SR))/SR;add(h,s,a*np.exp(-1.5*q)*np.sin(2*np.pi*(62*q-7*np.minimum(q,2)**2)))
for s,a in((.15,.6),(S['B']-.1,.5),(S['D']+3.2,.8),(S['F']+4.8,.8),(S['H']+1.0,.6),(S['H']+5.4,1),(S['J']+5.1,1.2),(S['K']+4.9,.9),(S['L']+5.1,1.3)):boom(s,a)
# off-hook hum on the phone shot
hm=(np.sin(2*np.pi*350*t)+np.sin(2*np.pi*440*t))*((t>S['G']+.1)&(t<S['H']-.3));hm=sosfilt(butter(2,[300,900],btype='band',fs=SR,output='sos'),hm)
ir=np.exp(-np.linspace(0,7,3*SR))*r.standard_normal(3*SR);ir/=np.sqrt((ir**2).sum());p=.5*p+.7*fftconvolve(p,ir)[:n];tk=tk+.3*fftconvolve(tk,ir)[:n]
nz=lambda a:a/np.abs(a).max()
b=.26*nz(dr)+.055*nz(st)+.06*w+.20*nz(p)+.05*nz(tk)+.42*nz(h)+.018*nz(hm)
b*=np.clip(t/.4,0,1)*np.clip((T-t)/1.2,0,1);sf.write('bed.wav',np.clip(b,-1,1),SR)
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i','bed.wav','-filter_complex','[0:a]loudnorm=I=-17:TP=-2,aresample=44100[v];[1:a]volume=.62[b];[v][b]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=.88','-t',str(T),'-ac','2','-ar','48000','mix.wav'],check=True)
