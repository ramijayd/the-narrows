import numpy as np
from PIL import Image
n=1024
rng=np.random.default_rng(55)
def f(w,h,ex):
 x=np.fft.fftfreq(n)[None,:]*n/w
 z=np.fft.fftfreq(n)[:,None]*n/h
 k=np.sqrt(1.e-5+x*x+z*z)
 a=np.fft.fft2(rng.normal(size=(n,n))) * np.exp(-.8/k**2)/k**ex
 return np.fft.ifft2(a).real
def norm(a,b=39):return (128+b*a/a.std()).clip(1,254).astype('uint8')
a=f(12,22,2.45)
Image.fromarray(np.dstack([norm(np.roll(a,2,1)-a),norm(np.roll(a,2,0)-a),norm(f(7,7,1.45)),norm(f(65,65,1.6))])).save('noise.png')
