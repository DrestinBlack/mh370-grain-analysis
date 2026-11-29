import numpy as np, pandas as pd
for name in ['satellite_2d','satellite']:
 a=pd.read_csv('work/'+name+'_patch.csv').dropna()
 vy=a.by-a.y;vx=a.bx-a.x;a['ey']=abs(vy-a.plane_dy);a['ex']=abs((vx-a.plane_dx+39.8)%79.6-39.8);a['move']=a.ey<=5;a['fix']=abs(vy)<=5;a['both']=a.move & (a.ex<=5)
 a['window']=np.select([a.t<=203,a.g>=204],['early','late'],default='cross')
 for (mode,window),b in a.groupby(['mode','window']):
  for dist in [300,500]:
   c=b[b.dist_edge>=dist]
   print(name,mode,window,dist,len(c),c.g.nunique(),c.move.sum(),c.fix.sum(),c.both.sum(), 'majority_pairs',int((c.groupby('g').both.mean()>.5).sum()),'ghost',list((v:=c[c.path_edge>=150]).shape[:1])+[v.both.sum()], 'samehold',len(v:=c[c.same_hold==1]),v.both.sum())
