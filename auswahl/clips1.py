import json,sys
# je Szene: (id, Ausschnitt x, Stichwort oder None)
C={
25:[[(134017,.5,None)],[(1000,.85,None),(122354,.6,"Durchzug"),(2502,.5,"Nach")],[(21223,.68,None),(42014,.5,"dreh")],[(86867,.5,None)]],
27:[[(42420,.55,None)],[(154376,.4,None),(85087,.57,"abwischen")],[(364656,.6,None),(86867,.5,"Stell")],[(259050,.35,None)]],
29:[[(112514,.75,None)],[(2502,.5,None),(33256,.5,"kochst"),(23219,.5,"setzt")],[(42014,.5,None),(135165,.6,"Räumen")],[(154140,.0,None)]],
30:[[(93402,.6,None)],[(93403,.0,None),(209147,.5,"Außenwand")],[(135165,.6,None),(154140,.0,"Sofa")],[(86867,.5,None)]],
31:[[(35778,.05,None)],[(85083,.6,None),(209147,.5,"Wand"),(61296,.55,"Dämpfe")],[(37187,.9,None),(1000,.85,"offenem"),(23219,.5,"Ursache")],[(259050,.35,None)]],
35:[[(61296,.55,None),(59476,.5,"Urlaub")],[(34533,.3,None),(49816,.8,"Arzt"),(197,.5,"Internet")],[(49808,.6,None),(85081,.5,"weg,")],[(86867,.5,None)]],
36:[[(23769,.2,None),(42166,.55,"weißer")],[(262188,.5,None),(197486,.5,"Labor"),(209147,.5,"dich")],[(85081,.5,None),(23219,.5,"Wichtiger")],[(259050,.35,None)]],
}
def go(C):
    for n,sc in C.items():
        p=f"woche/{n}/spec.json"; s=json.load(open(p)); t=json.load(open(f"woche/{n}/timing.json")); assert len(sc)==len(s["scenes"])
        for k,(a,cl) in enumerate(zip(s["scenes"],sc)):
            a["clips"]=[{"id":i,"x":x,"ss":0,**({"cue":c} if c else {})} for i,x,c in cl]
            st=t["scenes"][k]; at=[]
            for i,x,c in cl:
                if c is None: at.append(st["start"]); continue
                m=[w for w in st["words"] if c.lower() in w[0].lower()]; assert m,(n,k,c); at.append(m[0][1])
            d=[round(b-a_,1) for a_,b in zip(at,at[1:]+[st["end"]])]
            if min(d)<1: print("ACHTUNG kurz",n,k,d)
        json.dump(s,open(p,"w"),ensure_ascii=False,indent=1)
if __name__=="__main__": go(C)
