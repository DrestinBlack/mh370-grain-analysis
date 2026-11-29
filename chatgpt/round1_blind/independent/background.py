"""Check same-hold cloud displacement independently of the aircraft locator using scene features."""
import numpy as np,pandas as pd,cv2
from satellite import movie
cv2.setNumThreads(1)
a=movie('satellite_2d')
b=pd.read_csv('work/satellite_2d_patch.csv')
pairs=b[(b['mode']=='median')&(b.same_hold==1)][['g','t']].drop_duplicates()
tr=pd.read_csv('work/satellite_2d_track.csv').set_index('g')
sift=cv2.SIFT_create(nfeatures=800,contrastThreshold=.015);matcher=cv2.BFMatcher();cv2.setRNGSeed(42)
def features(i):
 im=cv2.resize(a[i],(640,360));mask=np.full_like(im,255)
 x,y=tr.loc[i];cv2.circle(mask,(round(x/2),round(y/2)),75,0,-1);mask[-9:]=0
 return sift.detectAndCompute(im,mask)
rows=[]
for g,t in pairs.to_numpy():
 ka,da=features(g);kb,db=features(t);D=[]
 for p,q in matcher.knnMatch(da,db,k=2):
  if p.distance<.72*q.distance:
   D.append(2*(np.asarray(kb[p.trainIdx].pt)-ka[p.queryIdx].pt))
 if len(D)>=5:
  dx,dy=np.median(D,axis=0);rows.append([g,t,len(D),dx,dy])
d=pd.DataFrame(rows,columns=['g','t','features','dx','dy']);d.to_csv('work/background.csv',index=False)
e=d[d.t<=203];print(len(e),e[['dx','dy']].abs().max().to_dict(),e.features.min())
