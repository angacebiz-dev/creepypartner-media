import sys,json,numpy as np,soundfile as sf,subprocess
from kokoro_onnx import Kokoro
from spoken import speak
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
L=[("A","January second, nineteen thirty-five. Kansas City, Missouri.",.35),
("B","A young man walks into the Hotel President, and signs the register as Roland T. Owen, of Los Angeles.",.45),
("C","He unpacks only three things. A hairbrush. A comb. And toothpaste.",.45),
("D","He asked for a room that doesn't face the street. They gave him ten forty-six.",.6),
("E","That afternoon, the maid comes in with towels, and finds him sitting in the dark.",.5),
("F","There's a note on the desk. Don. I will be back in fifteen minutes. Wait.",.9),
("G","Two mornings later, the phone in ten forty-six is off the hook. And nobody is on the line.",.6),
("H","When a bellboy finally unlocks the door, the man is on his hands and knees, badly hurt. Somebody had tied him up.",.6),
("I","His clothes are gone. All of them. So are the hotel's towels.",.6),
("J","The newspapers said a detective asked him who did it. His answer was one word. Nobody.",1.0),
("K","He died just after midnight. And then the police found their second problem. The name wasn't his.",.8),
("L","This is the story of the man in room ten forty-six. And of the people who kept calling about him, after he was dead.",2.6)]
SR=44100;t=.6;au=[np.zeros(int(SR*t))];tl=[]
r=2**(-1/12)
for i,x,g in L:
    s,sr=speak(k,x,voice="bm_lewis",speed=.93,lang="en-us");sf.write("t.wav",s,sr)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i","t.wav","-af",f"asetrate=24000*{r:.4f},aresample=24000,atempo={.99/r:.4f},highpass=f=60,lowpass=f=10500,acompressor=threshold=-20dB:ratio=3:attack=5:release=120","-ar","44100","u.wav"],check=True)
    a,_=sf.read("u.wav");tl.append([i,round(t,2),round(t+len(a)/SR,2),x]);au+=[a,np.zeros(int(SR*g))];t+=len(a)/SR+int(SR*g)/SR
sf.write("voice.wav",np.concatenate(au),SR);json.dump(tl,open("tl.json","w"),indent=0);print(t);[print(z) for z in tl]
