"""Run from the parent directory. work/drone.cb is contiguous native 640x360 Cb."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, cv2, csv, collections
from pathlib import Path
cv2.setNumThreads(1)
a=np.memmap('work/drone.cb',np.uint8,'r',shape=(1489,360,640))
indices=np.arange(8,52) # fully contained: 32*n through 32*n+31 inside [243,1677)
# Last strip n=51 ends at 1663.
def run(tag,lo,hi,lagscan=False):
 b=np.empty((len(a),350,478),np.float32)
 for i,raw in enumerate(a):
  crop=raw[5:355,81:559].astype('f')
  b[i]=cv2.GaussianBlur(crop,(0,0),lo)-cv2.GaussianBlur(crop,(0,0),hi)
 b-=b.mean(axis=0,dtype='d').astype('f')
 def high(i):return b[i]-(b[i-2]+b[i+2])*.5
 def tiles(r):
  up=cv2.resize(r,(1434,350),interpolation=cv2.INTER_LINEAR)
  s=np.stack([up[:,32*n-243:32*n+32-243].ravel() for n in indices])
  s-=s.mean(1,keepdims=True)
  return s/np.linalg.norm(s,axis=1)[:,None]
 if lagscan:
  with open('work/lag_scan.csv','w') as out:
   w=csv.writer(out);w.writerow(['f','lag','median_best_ncc'])
   for f in range(18,1370,83):
    base=tiles(high(f))
    for lag in range(1,97):
     scores=tiles(high(f+lag))@base.T
     w.writerow([f,lag,np.median(scores.max(1))])
  return
 with open('work/drone_'+tag+'.csv','w') as out,open('work/whole_'+tag+'.csv','w') as whole:
  w=csv.writer(out);w.writerow(['f','lag','n','best_m','pred_m','best_ncc'])
  v=csv.writer(whole);v.writerow(['f','lag','ncc'])
  for f in range(2,1454,7):
   r=high(f); s=tiles(r)
   for lag in (32,31):
    t=high(f+lag)
    v.writerow([f,lag,np.corrcoef(r.ravel(),t.ravel())[0,1]])
    scores=tiles(t)@s.T
    d=((f+36)>>5)^((f+68)>>5)
    for j,n in enumerate(indices):
     k=np.argmax(scores[j]);w.writerow([f,lag,n,indices[k],((n+8)^d)-8,scores[j,k]])
 del b

if __name__=='__main__':
 import sys
 if '--lags' in sys.argv:run('main',.7,3.,True)
 else:
  for args in [('main',.7,3.),('alternate',1.2,4.5)]:run(*args)
