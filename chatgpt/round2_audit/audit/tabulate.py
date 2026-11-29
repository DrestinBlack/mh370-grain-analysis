from pathlib import Path
import pandas as pd, numpy as np
bg=pd.read_csv('audit/background.csv')
results=[]
for name in ['satellite_2d','satellite']:
    a=pd.concat([pd.read_csv(f'audit/{name}_{i}.csv') for i in range(3)])
    a=a.merge(bg,on=['g','t'],how='left')
    a['dy']=a.by-a.y
    for mode,s in a.groupby('mode'):
        for interval,z in [('early',s[s.t<=203]),('straddle',s[(s.g<=203)&(s.t>203)]),('late',s[s.g>=204]),('Claude_early',s[s.g<=203])]:
            for dist in [0,300,500]:
                z0=z[z.dist_edge>=dist]
                for case,k in [('all',z0),('still',z0[(z0.bgx.abs()<2)&(z0.bgy.abs()<2)]),('both_possible',z0[(z0.y+z0.bgy).between(0,500)&(z0.y+z0.plane_dy).between(0,500)])]:
                    k=k[k.reliable.eq(True)&((k.plane_dy-k.bgy).abs()>8)]
                    for zmin,tol in [(-999,5),(-999,3),(6,5),(6,3)]:
                        t=k[k.z>zmin]
                        air=((t.dy-t.plane_dy).abs()<=tol);ground=((t.dy-t.bgy).abs()<=tol)
                        results.append([name,mode,interval,dist,case,zmin,tol,len(z0),z0.g.nunique(),k.g.nunique(),len(k),len(t),t.g.nunique(),air.sum(),ground.sum(),(~(air|ground)).sum(),(air&ground).sum(),t[air].g.nunique(),t[ground].g.nunique()])
    if name=='satellite_2d':
        old=pd.read_csv('work/background.csv').rename(columns={'dy':'old_bgy','dx':'old_bgx'})
        q=a[(a['mode']=='median')&(a.t<=203)&(a.dist_edge>=300)&(a.same_hold==1)].merge(old,on=['g','t'])
        q=q[(q.old_bgx.abs()<2)&(q.old_bgy.abs()<2)]
        u=q[q.dy.abs()<=5].sort_values(['g','x'])
        u.to_csv('audit/eleven.csv',index=False)
        print('11 hits:',u[['g','x','y','dy','z','bgy','plane_dy']].round(2).to_string(index=False))
        for zmin in [-999,6]:
            for tol in [3,5]:
                v=q[q.z>zmin];print('old',zmin,tol,len(v),(v.dy.abs()<=tol).sum(),((v.dy-v.bgy).abs()<=tol).sum(),((v.dy-v.plane_dy).abs()<=tol).sum())
df=pd.DataFrame(results,columns='view mode interval distance case zmin tol searched pairs pairs_eligible patches_eligible clear clear_pairs air bg neither overlap airpairs bgpairs'.split())
df.to_csv('audit/results.csv',index=False)
print(df.query("view=='satellite_2d' and mode=='median' and case=='all' and zmin==6 and tol==3").to_string(index=False))
print(df.query("interval=='early' and distance==300 and zmin==6 and tol==3").to_string(index=False))
