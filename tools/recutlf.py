import json, os, subprocess, glob
S="/home/claude/creepypartner-media/tools/specs"; WK="/home/claude/partner/wk/"
for d in ['lf_dark11','lf_dark12','lf_dark13','lf_dark14','lf_dark15','lf_dark16','lf_dark17','lf_dark18']:
    out=WK+d+'_nf'
    if glob.glob(out+'/CreepyPartner_LF_*.mp4'): continue
    spec=json.load(open(f"{S}/{d}/spec.json"))
    need={}
    for l in spec['lines']:
        for sh in l.get('shots',[]):
            if sh.get('img'): f,n=sh['img'].split('/'); need.setdefault(f,set()).add(n)
    for f,ns in need.items():
        miss=[n for n in sorted(ns) if not os.path.exists(WK+f+'/'+n)]
        if not miss: continue
        crs=glob.glob(f"{S}/*/credits_{f}.json")
        if not crs: print(d,'NO CREDITS',f,flush=True); continue
        os.makedirs(WK+f,exist_ok=True)
        subprocess.run(["python3","-I","/home/claude/partner/refetch.py",crs[0],WK+f,",".join(miss)])
        if not os.path.exists(WK+f+'/credits.json'):
            import shutil; shutil.copy(crs[0],WK+f+'/credits.json')
        still=[n for n in ns if not os.path.exists(WK+f+'/'+n)]
        if still: print(d,'MISSING',f,still,flush=True)
    story=[sh['img'] for l in spec['lines'] for sh in l.get('shots',[]) if sh.get('img')]
    for L in spec['lines']:
        if L['id']=='hook' and not L.get('shots'): L['shots']=[{"img":story[0],"mode":"in","tint":"dark"}]
        elif L['id']=='end' and not L.get('shots'): L['shots']=[{"img":story[-1],"mode":"pan","tint":"night"}]
    os.makedirs(out,exist_ok=True); json.dump(spec,open(out+'/spec.json','w'))
    r=subprocess.run(["nice","python3","/home/claude/partner/lf.py",out+'/spec.json'],capture_output=True,text=True,cwd=out)
    print(d,(r.stdout.strip().splitlines() or ['?'])[-1],r.stderr[-400:],flush=True)
print("LFDONE",flush=True)
