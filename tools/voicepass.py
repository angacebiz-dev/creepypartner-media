import sys,os
f,s=sys.argv[1],os.path.abspath(sys.argv[2]); src=open("/home/claude/partner/"+f).read().split("# ---------------- shots")[0]
sys.argv=[f,s,"--revoice"]; exec(compile(src,f,"exec"),{"__name__":"__main__","__file__":"/home/claude/partner/"+f})
