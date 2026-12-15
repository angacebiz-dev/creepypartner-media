import json, os, subprocess, glob, shutil
S="/home/claude/creepypartner-media/tools/specs"; WK="/home/claude/partner/wk/"
order=['v_win2','v_okc','v_bul','v_wtp','v_clown','v_linc','v_kwc','v_joli']
for d in order:
    if glob.glob(WK+d+'_nf/CreepyPartner_*.mp4'): continue
    spec=json.load(open(f"{S}/{d}/spec.json"))
    cov=spec['cover']['img']
    imgs=[sh['img'] for l in spec['lines'] for sh in l.get('shots',[]) if sh.get('img')]+[cov]
    need={}
    for i in imgs:
        f,n=i.split('/'); need.setdefault(f,set()).add(n)
    for f,ns in need.items():
        miss=[n for n in sorted(ns) if not os.path.exists(WK+f+'/'+n)]
        cr=f"{S}/{d}/credits_{f}.json"
        if miss and os.path.exists(cr):
            subprocess.run(["python3","-I","/home/claude/partner/refetch.py",cr,WK+f,",".join(miss)])
        os.makedirs(WK+f,exist_ok=True)
        if not os.path.exists(WK+f+'/credits.json') and os.path.exists(cr): shutil.copy(cr, WK+f+'/credits.json')
        still=[n for n in ns if not os.path.exists(WK+f+'/'+n)]
        if still: print(d,'MISSING',f,still,flush=True)
    l1=[l for l in spec['lines'] if l.get('shots')][0]['shots'][0]['img']
    for L in spec['lines']:
        if L['id']=='hook' and not L.get('shots'):
            L['shots']=[{"img":cov,"mode":"in","tint":"dark"}]
        elif L['id']=='end' and not L.get('shots'):
            L['shots']=[{"img":cov,"mode":"pan","tint":"night"}]
    out=WK+d+'_nf'; os.makedirs(out,exist_ok=True)
    json.dump(spec,open(out+'/spec.json','w'))
    r=subprocess.run(["python3","/home/claude/partner/doc.py",out+'/spec.json'],capture_output=True,text=True,cwd=out)
    print(d, (r.stdout.strip().splitlines() or ['?'])[-1], r.stderr[-400:], flush=True)
print("ALLDONE",flush=True)
