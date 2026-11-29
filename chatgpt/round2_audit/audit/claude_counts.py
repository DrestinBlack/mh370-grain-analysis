import numpy as np,pandas as pd
b=pd.read_csv('audit/claude_cloud_consensus.csv')
s=pd.read_csv('audit/cloud_shifts.csv').merge(b,on=['g','t'])
s['yv']=(s.dy-s.bgy).abs()<=3
b=b.merge(s.groupby('g').yv.sum().rename('votes_y'),on='g')
print('cloud pairs by y votes',b.votes_y.value_counts().sort_index().to_dict())
print(s[s.g==89][['g','t','dx','dy','peak','bgx','bgy']].to_string(index=False))
a=pd.DataFrame(np.load('audit/claude_rows.npy'),columns='g x y peak z dx dy ax ay'.split())
a=a[(a.z>6)&(a.g<=203)].merge(b,on='g')
d=a[(a.ay-a.bgy).abs()>8]
for title,z in [('original',d),('y two votes',d[d.votes_y>=2]),('xy two votes',d[d.within3>=2]),('xy strict early',d[(d.within3>=2)&(d.t<=203)])]:
 print(title,len(z),z.g.nunique(),sum((z.dy-z.ay).abs()<=3),sum((z.dy-z.bgy).abs()<=3))
print('data support across cloud estimates',len(b),(b.votes_y<2).sum(),(b.within3<2).sum())
