"""Check track using raw-picture aircraft templates. No hold median is used to locate the plane."""
import cv2,numpy as np,pandas as pd
from satellite import movie,anchors,holds
cv2.setNumThreads(1)
a=movie('satellite_2d');main=pd.read_csv('work/satellite_2d_track.csv').set_index('g')
# Centers read from each template's aircraft image, using the first locator to anchor the template just once per hold.
refs=[21,75,125,165,201,245];rows=[]
def spatial(g):
 im=a[g].astype('f');return cv2.GaussianBlur(im,(0,0),1.5)-cv2.GaussianBlur(im,(0,0),9.)
for h,((lo,hi),ref) in enumerate(zip(holds,refs)):
 cx,cy=np.round(main.loc[ref]).astype(int);template=spatial(ref)[cy-20:cy+21,cx-35:cx+36]
 seeds=np.array(anchors[h])
 for g in range(lo,hi+1):
  if g not in main.index:continue
  x,y=[round(4*np.interp(g,seeds[:,0],seeds[:,i])) for i in (1,2)]
  u=max(0,x-110);v=max(0,y-70);roi=spatial(g)[v:y+71,u:x+111]
  _,c,_,(bx,by)=cv2.minMaxLoc(cv2.matchTemplate(roi,template,cv2.TM_CCOEFF_NORMED))
  rows.append([g,bx+u+35,by+v+20,c])
pd.DataFrame(rows,columns=['g','x','y','ncc']).to_csv('work/alternate_track.csv',index=False)
