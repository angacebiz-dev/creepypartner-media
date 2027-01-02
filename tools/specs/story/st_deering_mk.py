"""Shots for st_deering. Run after deer_docs.py + deer_prep.py."""
import json,os,sys; W='/home/claude/partner/wk/'; sys.path.insert(0,W)
from st_deering_script import S
LAB={'uscg':"Real Coast Guard film from the 1930s, not this event: 'The Story of the U.S. Coast Guard' (U.S. National Archives, public domain)",
'code4':"Old movie film, not the real event: 'The Code of the Sea', 1924 (Prelinger / archive.org)",'code5':"Old movie film, not the real event: 'The Code of the Sea', 1924 (Prelinger / archive.org)",
'dsea':"Old movie film, not the real ship: 'Down to the Sea in Ships', 1922 (public domain, archive.org)",'danm':"Newsreel film of another ship, the Danmark, 1945 (U.S. National Archives, public domain)",
'rough':"Real sea film from around 1900, place not given: 'Rough Sea' (public domain, archive.org)"}
def v(f,t,rate=.65,tint="grey",**k): return {"vid":f"vid/{f}.mp4","t":t,"tint":tint,"rate":rate,"label":LAB[f],"trim":.05,**k}
def p(i,mode="in",tint=None,note="",**k): return {"img":i+".jpg","mode":mode,"tint":tint,"note":note,**k}
def d(i,mode="in",scrim=True): return {"img":f"de_np/{i}.jpg","mode":mode,"tint":None,"scrim":scrim}
FP="File photo, not the real ship. "; F="File photo. "; L=lambda n,mode="in",tint=None,**k:p("de_loc/"+n,mode,tint,**k)
CH="An old map, not the ship's. "
X={
"h1":[v('uscg',3307,.6),p("de_real/deer_full","in"),v('uscg',1985.5)],
"h2":[p("dx_galley/f04","in","dark",FP),v('code4',470.6,.33),p("dx_chart/f01","in","dark",CH)],
"h3":[v('dsea',4758,.6),p("de_real/deer_close","in"),v('danm',104.3,.5)],
"a1":[L("x_launch"),p("de_bath/f02","pan","dark","The river at Bath, Maine, today. "),L("x_palmer","pan")],
"a2":[L("x_coalp"),v('uscg',3320,.5),L("x_pcoal")],
"a3":[v('dsea',4730,.6),L("x_old"),p("dx_lew/f05","in","dark","The coast of Delaware, today. ")],
"a4":[L("x_port"),L("portland2","pan"),v('dsea',2122,.5)],
"a5":[p("dx_deck/f07","in","dark",FP),v('dsea',4885.2,.3),v('danm',86.2,.5)],
"a6":[L("x_rio1"),L("x_rio3"),L("x_rio2")],
"a7":[L("x_brid"),p("de_barb/f10","pan","dark","Bridgetown, Barbados, today. ")],
"a9":[p("dx_jail/f00","in","dark","File photo, another jail. "),v('danm',95.3,.5),v('uscg',3323.3,.4)],
"b1":[L("x_lsny"),L("x_lsb"),p("de_cape/f00","in",None,"The Cape Lookout lighthouse, today. ")],
"b2":[v('dsea',4718,.5),p("dx_anch/f07","in","dark",F),L("x_lsd","in","dark")],
"b3":[v('code4',299.3,.5),d("her_not"),v('dsea',4876,.5)],
"b4":[v('dsea',3896.3,.4),v('danm',74,.4),p("dx_deck/f13","in","dark",FP)],
"b5":[p("de_real/deer_full","in"),p("de_real/deer_close","in")],
"b6":[v('uscg',3062,.35),d("her_noresp"),v('uscg',3089.5,.6)],
"b7":[v('code4',290,.3),p("dx_pen/f09","pan","dark","File photo, not the real list. "),v('danm',80,.4),v('rough',20,.5)],
"b8":[v('dsea',4724,.4),v('dsea',4762,.4),p("de_hatt/f00","in",None,"The Cape Hatteras lighthouse. "),v('dsea',4890,.4)],
"b9":[v('uscg',3311,.5),v('uscg',3263.5,.6)],
"c1":[L("x_hw","in","dark"),v('uscg',3266,.5),p("de_real/deer_close","out")],
"c2":[v('uscg',3645.5,.7,focus=.95),v('uscg',3650,.7,focus=.95),v('code4',567.5,.7)],
"c3":[v('uscg',2012,.6),v('uscg',1920.5,.6),v('uscg',1946,.5)],
"c4":[p("dx_galley/f01","in",None,FP),p("dx_galley/f04","out","dark",FP)],
"c5":[p("de_bino/f05","in","dark","An old drawing of a sextant. "),p("dx_bunk/f08","in","dark",FP),v('code4',74,.3),p("dx_lant/f03","in",None,F)],
"c6":[v('danm',91.3,.28),v('code5',577,.35)],
"c7":[p("dx_bunk/f06","in","dark",FP),p("dx_bunk/f07","in","dark",FP)],
"c8":[p("dx_chart/f01","in",None,CH),p("dx_chart/f04","pan","dark",CH)],
"c9":[p("dx_chart/f02","in","dark","File photo, not the real map. ",focus=1.0)],
"c10":[L("x_lsny","out","dark"),v('dsea',4902.5,.4)],
"c11":[p("dz_cat/f01","in",None,"File photo, not the ship's cat. "),p("dz_cat/f03","in",None,"File photo, not the ship's cat. "),d("wh_parrot"),d("wh_gulls")],
"d1":[v('uscg',212,.5),p("dx_bottle/f04","in","night",F),p("de_wreck/f13","in","dark","Cape Hatteras, today. ")],
"d2":[d("wt_terms"),d("wt_bottle")],
"d4":[d("ri","in"),d("ri_lamp"),d("stl","in")],
"d5":[d("ken_unan"),p("dx_bottle/x_sea","in",None,F)],
"d6":[L("x_swn"),d("wt_foul")],
"d7":[d("wt_head"),d("ken_senator"),d("idt"),v('rough',34,.6)],
"d8":[p("de_type/f03","in","dark",F),p("de_type/f00","pan","dark",F),p("dx_pen/f09","in","night","File photo, not the real note. ")],
"d9":[d("her_joke")],
"d10":[d("her_swamp"),p("dz_swamp/f08","in","night",F),d("ind_job"),L("x_hat2","in","dark")],
"d11":[d("her_law")],
"e1":[v('uscg',206,.5),p("dz_tele/f00","in","dark",F),L("x_fish","in")],
"e2":[p("de_type/f01","pan","night",F),L("x_v1","in","dark"),p("dz_tele/f02","in","dark",F)],
"e3":[p("dz_file/f01","pan","dark",F)],
"e4":[L("x_v2"),v('danm',105.4,.25),v('dsea',4001,.5)],
"e5":[v('danm',83.3,.4),v('dsea',4914,.5)],
"e6":[v('danm',63.8,.3),v('danm',59.2,.3)],
"e7":[L("x_cop1"),L("x_cop2")],
"e8":[v('dsea',4766,.3),p("dz_file/f06","in","dark",F),v('dsea',4003.5,.4)],
"e9":[p("dx_storm/f06","in","dark",F)],
"f1":[d("es_mut"),v('dsea',3882,.5),p("dx_chart/f01","pan","night",CH)],
"f2":[p("de_real/deer_close","in","dark"),L("x_lsb","out","dark")],
"f3":[d("ind_nomys"),v('code4',582,.6),v('uscg',1980,.5),v('code5',253,.5)],
"f4":[d("ind_sails"),v('danm',99.4,.35),v('uscg',3057.3,.3)],
"f5":[d("her_low"),d("her_mystery")],
"f6":[v('uscg',3092,.5),v('code4',431,.5),v('code5',585,.4)],
"f7":[p("dx_chart/f02","out","dark","File photo, not the real map. ",focus=1.0),p("de_real/deer_full","out"),v('uscg',2001,.5)],
"f8":[v('code4',120.5,.3),p("dx_bunk/f08","out","night",FP),p("dx_galley/f04","in","night",FP)],
"f9":[v('uscg',1960.5,.5),p("de_real/remains","in"),v('uscg',2020,.3)],
"f10":[p("dx_bible/f08","in","dark","File photo, not the captain's. "),p("de_real/remains","out","dark")],
"f11":[p("de_real/deer_full","in","dark"),v('dsea',4904.2,.3),v('rough',44,.4)],
}
for l in X.values():
    for q in l:
        if q.get("img","").startswith(("de_real/","dx_bible","de_loc/x_ls")): q["scrim"]=True
LN=[{"id":i,"text":t,**o,**({"shots":X[i]} if i in X else {})} for i,t,o in S]
json.dump({"id":"Deering","speed":.92,"lines":LN},open(W+'st_deering/spec.json','w'),ensure_ascii=False,indent=0)
sh=[s for l in LN for s in l.get('shots',[])]; print(len(LN),'lines',len(sh),'shots'); print('missing',[s for s in sh if not os.path.exists(W+(s.get('img') or s['vid']))]); print('no shots',[l['id'] for l in LN if not l.get('shots') and not l.get('card')])
from collections import Counter; print([k for k,c in Counter(s.get('img') for s in sh if s.get('img')).items() if c>1])
