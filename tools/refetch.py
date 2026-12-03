import sys, json, re, os, urllib.request
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) CreepyPartnerVideoTool/1.0"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
cred, outdir, names = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
c=json.load(open(cred)); os.makedirs(outdir,exist_ok=True)
oc={}
for n in names:
    v=c[n]; pid=v['pid']
    try:
        h=get(v['url']+'/').decode('utf8','ignore').replace('\\/','/')
        urls=set(re.findall(r'(?:https:)?//live\.staticflickr\.com/\d+/'+pid+r'_[0-9a-f]+(?:_[a-z0-9])?\.jpg',h))
        def rank(u):
            m=re.search(r'_([a-z0-9])\.jpg$',u.split(pid)[1]); s=m.group(1) if m and len(u.split(pid)[1].split('_'))>2 else 'z0'
            return {'b':0,'c':1,'h':2,'k':3,'z':4}.get(s,9)
        best=sorted(urls,key=rank)[0]
        if best.startswith('//'): best='https:'+best
        open(f'{outdir}/{n}','wb').write(get(best)); oc[n]=v; print('ok',n,best)
    except Exception as e: print('ERR',n,e)
old=json.load(open(outdir+'/credits.json')) if os.path.exists(outdir+'/credits.json') else {}
old.update(oc); json.dump(old,open(outdir+'/credits.json','w'),indent=1)
