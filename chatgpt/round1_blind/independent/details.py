import numpy as np,pandas as pd
from pathlib import Path
raw=pd.read_csv('work/satellite_2d_patch.csv')
track=pd.read_csv('work/alternate_track.csv').set_index('g')
lines=[]
for mode,b in raw.groupby('mode'):
 b=b.assign(dx=b.bx-b.x,dy=b.by-b.y)
 for sel,p in [('early',b[b.t<=203]),('cross',b[(b.g<=203)&(b.t>203)]),('late',b[b.g>=204])]:
  for cut in [300,500]:
   q=p[p.dist_edge>=cut]
   def row(group,q,tx,ty):
    y=abs(q.dy-ty)<=5;x=abs((q.dx-tx+39.8)%79.6-39.8)<=5
    fixed=abs(q.dy)<=5
    lines.append([mode,sel,cut,group,len(q),q.g.nunique(),y.sum(),fixed.sum(),(x&y).sum(),(fixed & (abs((q.dx+39.8)%79.6-39.8)<=5)).sum()])
   for label,z in [('all',q),('paired_grid',q[q.g%4==0]),('samehold',q[q.same_hold==1]),('ghost150',q[q.path_edge>=150]),('center_distance',p[p.dist_center>=cut]),('vertical_in_bounds',q[(q.y+q.plane_dy>=0)&(q.y+q.plane_dy+220<=720)]),('exclude_cloud_and_clipped',q[~(q.g.between(30,41)|q.t.between(30,41)|q.g.between(13,15)|q.g.between(223,225)|q.t.between(223,225))])]:
    row(label,z,z.plane_dx,z.plane_dy)
   good=[track.loc[g,'ncc']>=.6 and track.loc[t,'ncc']>=.6 for g,t in zip(q.g,q.t)]
   z=q.loc[good];ds=track.loc[z.t,['x','y']].to_numpy()-track.loc[z.g,['x','y']].to_numpy()
   row('alternative_track',z,ds[:,0],ds[:,1]);row('primary_same_subset',z,z.plane_dx,z.plane_dy)
o=pd.DataFrame(lines,columns='mode window cutoff subset patches pairs moving_y fixed_y moving_joint fixed_joint'.split())
o.to_csv('work/satellite_checks.csv',index=False)
print(o[(o['mode']=='median')&(o.window=='early')].to_string(index=False))
print(pd.read_csv('work/lag_scan.csv').groupby('lag').median_best_ncc.median().nlargest(9))
