from stack import *
def group(parts,name):
    return Compound(children=parts,label=name)
def safe_compare(a,b):
    ba=[o.bounding_box()for o in a];bb=[o.bounding_box()for o in b]
    ops=0
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            if any(min(h,k)-max(l,w)<.000001 for h,k,l,w in zip(ba[i].max,bb[j].max,ba[i].min,bb[j].min)):continue
            r=check([x,y]);assert not r['bad'],r
            ops+=1
    return ops
