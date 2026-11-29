"""Instrument the supplied script's cloud matcher. Reuse its decode and exact operations for this audit only."""
from pathlib import Path
import numpy as np, pandas as pd
p=Path('upload/sat_layer.py').read_text()
head=p[:p.index('res = {}')]
q=p[p.index('need = sorted'):p.index('for g in (59, 146)')]
q=q.replace('    if len(shifts) >= 2:', '    stored[g]=shifts.copy()\n    if len(shifts) >= 2:')
ns={}
exec(head,ns)
a=np.memmap('work/claude.gray','u1','r').reshape(-1,720,1280)
ns['decode']=lambda frames:{f:a[f//4].astype('f') for f in frames}
r={g for a,b in ns['HOLDS'] if b<=300 for g in range(a,b+1) if g in ns['track']}
ns['rows']=[(g,) for g in sorted(r) if g+32 in r];ns['stored']={}
exec(q,ns)
rows=[]
for g,sh in ns['stored'].items():
    if len(sh)<2:continue
    d=np.array(sh);bgx,bgy,_=ns['bg'][g]
    consensus=(np.linalg.norm(d[:,:2]-[bgx,bgy],axis=1)<=3).sum()
    rows.append([g,g+32,len(sh),consensus,bgx,bgy])
pd.DataFrame(rows,columns='g t patches within3 bgx bgy'.split()).to_csv('audit/claude_cloud_consensus.csv',index=False)
patches=[[g,g+32,dx,dy,peak] for g,items in ns['stored'].items() for dx,dy,peak in items]
pd.DataFrame(patches,columns='g t dx dy peak'.split()).to_csv('audit/cloud_shifts.csv',index=False)
