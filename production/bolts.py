import cv2 as cv,numpy as np
from random import Random
def bolt(s):
 r=Random(s)
 n=2048
 a=np.zeros((n,n),np.uint8)
 def gen(start,end,depth,rough):
  if depth==0:return [start,end]
  d=np.linalg.norm(end-start)
  mid=(start+end)/2.+d*np.array([r.gauss(0,rough),r.gauss(0,rough*.62)])
  return gen(start,mid,depth-1,rough)[:-1]+gen(mid,end,depth-1,rough)
 def thread(x,y,d,k):
  pts=gen(x,y,d,.113 if k==0 else .143)
  N=len(pts)-1
  for j in range([17,4,2,0][k]):
   i=r.randint(4,N-7)
   st=pts[i]
   v=pts[i+3]-st; v=v/(np.linalg.norm(v)+.0001)
   w=(y-x)/np.linalg.norm(y-x)
   v=v*.38+w*.62+np.array([r.uniform(-1.3,1.3),r.uniform(-.37,.41)])
   length=(min(.5,1.2-i/N)*r.uniform(.12,1.32))*np.linalg.norm(y-x)
   if length>.013:thread(st,st+v*length,d-2,k+1)
  power=[255,135,72,33][k]*r.uniform(.77,1.0)
  for i in range(N):
   q=1-i/N if k else min(1,i*14/N)
   if k==0 and s==23:q*=min(1.,(1-i/N)*10)
   cv.line(a,(pts[i]*n).astype(int),(pts[i+1]*n).astype(int),int(power*q**.55),max(1,round([4,2,1,1][k]*q)),cv.LINE_AA)
 if s==23:thread(np.array([.86,.12]),np.array([.18,.67]),11,0)
 else:thread(np.array([r.uniform(.27,.64),.07]),np.array([.5,1.02]),11,0)
 b=cv.resize(a.astype('float32'),(1024,1024),interpolation=cv.INTER_AREA)/255
 g=lambda s:cv.GaussianBlur(b,(0,0),s)
 f=b*.79+g(2.2)*.17+g(10)*.18+g(35)*.37
 return (np.sqrt(f.clip(0,1))*255).astype('uint8')
cv.imwrite('bolts.png',np.hstack([bolt(s) for s in [28,14,23,39]]))

