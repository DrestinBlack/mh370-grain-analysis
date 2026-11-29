"""Compute independent aircraft tracks and unrestricted best patch matches from decoded luma."""
import sys, csv, cv2, numpy as np
from pathlib import Path
cv2.setNumThreads(1)
holds=[(0,51),(59,99),(110,139),(146,186),(195,206),(212,276)]
# Coarse positions hand-read on a 320x180 contact sheet, inside each camera hold.
anchors=[[(13,125,1),(16,121,6),(28,94,33),(40,72,58),(51,53,83)],
 [(59,99,28),(70,102,52),(82,103,79),(90,107,98),(99,117,119)],
 [(110,89,59),(124,118,84),(139,162,115)],
 [(146,81,48),(160,121,69),(174,181,90),(186,237,106)],
 [(195,87,55),(206,130,65)],
 [(212,-5,85),(226,19,90),(240,93,94),(250,146,96),(260,198,98),(268,240,98),(276,283,97)]]
# First picture of the last hold: the aircraft is initially outside the image.
def movie(name):
 return np.memmap('work/'+name+'.y','u1','r').reshape(-1,720,1280)
def band(im,ratio):
 def smooth(s):return cv2.GaussianBlur(im,(0,0),s*ratio,sigmaY=s)
 return smooth(1.5)-smooth(6.)
def extract(name):
 stereo=name=='satellite'; a=movie(name); w=640 if stereo else 1280
 # Calibrate the left-eye coordinates to 2D using scene features. Affine fit has no grain or aircraft-track input.
 shape=np.array([[1.,0.,0.],[0.,1.,0.]])
 if stereo:
  sift=cv2.SIFT_create(nfeatures=1200); matcher=cv2.BFMatcher()
  source=[];dest=[]
  for g in [20,65,150,230]:
   k1,d1=sift.detectAndCompute(cv2.resize(movie('satellite_2d')[g],(640,720)),None)
   k2,d2=sift.detectAndCompute(np.ascontiguousarray(a[g,:,:640]),None)
   for p,q in matcher.knnMatch(d1,d2,k=2):
    if p.distance<.68*q.distance:
     source.append(k1[p.queryIdx].pt);dest.append(k2[p.trainIdx].pt)
  mat,inside=cv2.estimateAffine2D(np.float32(source),np.float32(dest),ransacReprojThreshold=2)
  mat[:,0]/=2;shape=mat
  print('left eye affine from full 2d',shape,'inliers',int(inside.sum()),flush=True)
 ratio=shape[0,0]; ys=shape[1,1]
 res=np.memmap('work/'+name+'.res','float32',mode='w+',shape=(277,720,w))
 track={}; holdid={}
 for h,(lo,hi) in enumerate(holds):
  raw=a[lo:hi+1,:,:w];med=np.median(raw,axis=0).astype('f')
  seeds=np.array(anchors[h]); seq=[]
  for g in range(lo,hi+1):
   diff=a[g,:,:w].astype('f')-med
   res[g]=band(diff,ratio)
   holdid[g]=h
   if h==0 and g<13 or h==5 and g<223:continue
   sx,sy=[4*np.interp(g,seeds[:,0],seeds[:,i]) for i in [1,2]]
   ex,ey=shape@np.array([sx,sy,1])
   x0=max(0,int(ex-80*ratio));x1=min(w,int(ex+80*ratio)+1)
   y0=max(0,int(ey-42));y1=min(720,int(ey+42)+1)
   # Enhance broad bright regions; use the bright connected component nearest the rough aircraft position,
   # with strength/area weighting to distinguish the aircraft from small points and its faint trail.
   roi=diff[y0:y1,x0:x1];bl=cv2.GaussianBlur(roi,(0,0),max(.8,3*ratio),sigmaY=2)
   _,labels,stats,centroids=cv2.connectedComponentsWithStats(np.uint8(bl>max(9.,.43*bl.max())))
   candidates=[]
   for j in range(1,len(stats)):
    mask=labels==j; yy,xx=np.nonzero(mask); weights=bl[mask];cx=x0+np.average(xx,weights=weights);cy=y0+np.average(yy,weights=weights)
    score=weights.sum()/(1+((cx-ex)/(36*ratio))**2+((cy-ey)/22)**2)
    candidates.append((score,cx,cy))
   if candidates:track[g]=max(candidates)[1:];seq.append((g,*track[g]))
  print(name,lo,hi,'tracked',len(seq),'sample',seq[::8],flush=True)
 res.flush()
 np.savetxt('work/'+name+'_track.csv',[(g,*p) for g,p in track.items()],delimiter=',',header='g,x,y',comments='')
 return a,res,track,holdid,ratio,ys
def rect_distance(x,y,w,h,c):
 return np.hypot(max(x-c[0],0,c[0]-(x+w-1)),max(y-c[1],0,c[1]-(y+h-1)))
def run(name):
 a,res,tr,ids,rx,ry=extract(name);w=res.shape[2];pw=round(40*rx);ph=220
 paths={i:[(p[0]/rx,p[1]/ry) for g,p in tr.items() if ids[g]==i] for i in range(6)}
 with open('work/'+name+'_patch.csv','w') as out:
  wr=csv.writer(out);wr.writerow('mode g t x y bx by score plane_dx plane_dy dist_center dist_edge path_edge same_hold'.split())
  for mode,lag in [('median',32),('wronglag',31),('temporal',32)]:
   def get(g):
    if mode!='temporal':return np.asarray(res[g])
    return band(a[g,:,:w].astype('f')-(a[g-1,:,:w].astype('f')+a[g+1,:,:w].astype('f'))*.5,rx)
   for g in sorted(tr):
    t=g+lag
    if t not in tr:continue
    if mode!='median' and g%4:continue
    if mode=='temporal' and any(ids.get(k-1)!=ids[k] or ids.get(k+1)!=ids[k] for k in (g,t)):continue
    start=get(g);target=get(t)
    for x2 in [52,210,368,526,684,842,1000,1158]:
     for y in (30,238,446):
      x=round(x2*rx+(25 if w==640 else 0));c=(tr[g][0]/rx,tr[g][1]/ry)
      src=(x/rx,y/ry,pw/rx,ph/ry);edge=rect_distance(*src,c)
      if edge<120:continue
      patch=start[y:y+ph,x:x+pw]
      if patch.std()<.03:continue
      corr=cv2.matchTemplate(target,patch,cv2.TM_CCOEFF_NORMED)
      _,sc,_,(bx,by)=cv2.minMaxLoc(corr)
      dx=(tr[t][0]-tr[g][0])/rx;dy=(tr[t][1]-tr[g][1])/ry
      dst=(bx/rx,by/ry,pw/rx,ph/ry)
      guard=min(min(rect_distance(*src,p) for p in paths[ids[g]]),min(rect_distance(*dst,p) for p in paths[ids[t]]))
      center=np.hypot(src[0]+src[2]/2-c[0],src[1]+src[3]/2-c[1])
      wr.writerow([mode,g,t,x/rx,y/ry,bx/rx,by/ry,sc,dx,dy,center,edge,guard,int(ids[g]==ids[t])])
    out.flush()
if __name__=='__main__':run(sys.argv[1])
