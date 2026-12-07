"""Design-based K7-SG estimators; no provider or simulator I/O."""
from __future__ import annotations
from collections import Counter
from math import isnan

def weighted_rate(values, weights):
    pairs=[(float(v),float(w)) for v,w in zip(values,weights) if v is not None and w>0]
    if not pairs: return None
    return sum(v*w for v,w in pairs)/sum(w for _,w in pairs)

def paired_binary_difference(a,b):
    pairs=[(x,y) for x,y in zip(a,b) if x in (0,1) and y in (0,1)]
    if not pairs: return {'estimable':False,'n':0,'difference':None,'discordant':0}
    return {'estimable':True,'n':len(pairs),'difference':sum(y-x for x,y in pairs)/len(pairs),'discordant':sum(x!=y for x,y in pairs)}

def holm_adjust(pvalues):
    indexed=sorted(enumerate(pvalues),key=lambda x:x[1]); out=[None]*len(indexed); running=0.0
    m=len(indexed)
    for rank,(idx,p) in enumerate(indexed):
        value=min(1.0,max(running,(m-rank)*float(p))); running=value; out[idx]=value
    return out

def missingness(rows):
    return dict(Counter(r.get('state','UNKNOWN') for r in rows))
