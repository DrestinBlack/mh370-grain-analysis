from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import cv2
cv2.setNumThreads(1)
def background():
    a=np.memmap('work/satellite_2d.y','u1','r').reshape(-1,720,1280)
    tr=pd.read_csv('work/satellite_2d_track.csv').set_index('g')
    tr.index=tr.index.astype(int)
    sift=cv2.SIFT_create(nfeatures=800,contrastThreshold=.015)
    matcher=cv2.BFMatcher()
    feats={}
    for g,(x,y) in tr.iterrows():
        im=cv2.resize(a[g],(640,360))
        mask=np.full_like(im,255)
        cv2.circle(mask,(round(x/2),round(y/2)),75,0,-1)
        mask[-9:]=0
        feats[g]=sift.detectAndCompute(im,mask)
    rows=[]
    for g in tr.index:
        for lag in [31,32]:
            t=g+lag
            if t not in tr.index:continue
            ka,da=feats[g];kb,db=feats[t]
            disps=[2*(np.asarray(kb[p.trainIdx].pt)-ka[p.queryIdx].pt) for p,q in matcher.knnMatch(da,db,k=2) if p.distance<.72*q.distance]
            if len(disps)<1:continue
            d=np.array(disps)
            near=np.linalg.norm(d[:,None]-d[None,:],axis=2)<=3
            cluster=near[np.argmax(near.sum(1))]
            dx,dy=np.median(d[cluster],axis=0)
            rows.append([g,t,dx,dy,cluster.sum(),len(d),cluster.sum()>=6 and cluster.mean()>=.5])
    pd.DataFrame(rows,columns='g t bgx bgy support candidates reliable'.split()).to_csv('audit/background.csv',index=False)
def maps(name,mod):
    w=1280 if name=='satellite_2d' else 640
    rx,ry=(1,1) if w==1280 else (.500019142,.999944641)
    r=np.memmap('work/'+name+'.res','f','r',shape=(277,720,w))
    rows=pd.read_csv('work/'+name+'_patch.csv')
    rows=rows[(rows['mode'].isin(['median','wronglag']))&(rows.g%3==mod)].copy()
    output=[]
    for p in rows.itertuples():
        x,y=round(rx*p.x),round(ry*p.y)
        template=r[p.g,y:y+220,x:x+round(40*rx)]
        corr=cv2.matchTemplate(r[p.t],template,cv2.TM_CCOEFF_NORMED)
        _,peak,_,(bx,by)=cv2.minMaxLoc(corr)
        assert (bx,by)==(round(rx*p.bx),round(ry*p.by))
        output.append((peak-np.median(corr))/corr.std())
    rows['z']=output
    rows.to_csv(f'audit/{name}_{mod}.csv',index=False)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='bg':background()
    else:maps(sys.argv[1],int(sys.argv[2]))
