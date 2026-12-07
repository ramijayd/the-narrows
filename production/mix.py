"""The Narrows. 48 kHz stereo master. Run after generating beats.json."""
import numpy as np, soundfile as sf, scipy.signal as sp,json
from pathlib import Path
R=48000
rng=np.random.default_rng(26)
TAU=np.pi*2.
t=np.arange(R*27)/R
master=np.zeros((len(t),2),float)
uni=rng.uniform
def curve(x,a,b):
 s=np.clip((x-a)/(b-a),0.,1.);return s*s*(3.-2*s)
def bump(t,a,s):return np.exp(-((t-a)/s)**2)
def filt(x,lo=0,hi=0,n=2):
 if lo:x=sp.sosfilt(sp.butter(n,lo,'high',fs=R,output='sos'),x,axis=0)
 if hi:x=sp.sosfilt(sp.butter(n,hi,'low',fs=R,output='sos'),x,axis=0)
 return x
def std(x):return x/np.std(x)
def peak(x):
 l=x.shape[0]//2400
 return max(np.sqrt(np.mean(x[:l*2400].reshape(l,-1)**2,axis=1)))
def put(x,start,vol,pan=0):
 pos=round(start*R);l=len(x)
 a=max(pos,0);b=min(pos+l,len(t))
 if b<=a:return
 x=x[a-pos:b-pos]
 if x.ndim==1:x=x[:,None]
 master[a:b]+=x*(vol*np.sqrt([1-pan,1+pan]))
def clip(j,start,vol,pan=0,rate=1,lo=45,hi=15500,cut=0,dur=20,fi=.008,fo=.22):
 fn=list(Path('.').glob(str(j)+'.*'))[0]
 with sf.SoundFile(fn) as f:
  sr=f.samplerate;f.seek(int(cut*sr));x=f.read(int(dur*sr),always_2d=True)
 u=np.arange(0,len(x),sr/R*rate)
 x=np.array([np.interp(u,np.arange(len(q)),q) for q in x.T]).T
 x=filt(x,lo,hi)
 T=np.arange(len(x))/R
 x*=(curve(T,0,fi)*curve(T,len(T)/R,len(T)/R-fo))[:,None]
 put(x,start,vol/peak(x),pan)
# Hard rain. Fine hiss and close transients, panning in the squalls.
near=curve(t,5.8,6.6)*curve(t,12.,11.27)
rain=.85+.09*np.cos(1.86*t)+.23*bump(t,13.88,1.97)+.09*near
for c in range(2):
 def noise():return rng.normal(size=len(t))
 x=std(filt(noise(),193,4236,1))
 y=std(filt(noise()*(uni(size=len(t))<.026),1409,10670,2))
 fine=std(filt(noise()*(uni(size=len(t))<.0061),491,1672,2))
 master[:,c]+=(.0132*x+.0067*y+.0075*fine)*rain
 wind=.63+.27*np.cos(.94*t-c*.49)+.46*bump(t,8,.88)+1.08*bump(t,14.97,1.39)
 murmur=std(filt(noise(),62,313))
 master[:,c]+=.021*wind*murmur
 # airy, shifting resonances at the edge of the wind
 tone=np.sin(TAU*(t*568+53*np.sin(.811*t)+35*np.cos(t*1.236)))
 master[:,c]+=tone*std(filt(noise(),0,66))*.0050*wind**2
# Wash moving from port to starboard
for i,j in enumerate(np.arange(-1.,28.,1.45)):
 clip('5_'+str(i%4),j+uni(-.4,.4),uni(.022,.041),uni(-.75,.75),uni(.62,1.13),47,6431)
# Thunder follows the flashes. Different distances, drift, and mountain echoes.
for st,src,offset,vol,side,speed,high,length in [
 (-.89,1,484.9,.071,-.53,.785,710,5.4),
 (3.21,1,134.75,.174,.37,.792,2061,6.38),
 (6.51,1,446.2,.057,-.58,.869,902,4.45),
 (8.87,1,642.69,.162,-.43,.956,5275,5.23),
 (13.66,1,537.62,.108,.23,.923,1559,4.17),
 (16.046,0,1.08,.222,.18,.954,10987,8.96),
 (16.134,1,296.05,.098,.51,.87,3145,2.74),
 (22.89,1,173.24,.139,-.49,.727,1976,4.76)]:
 clip(str(src)+'_0',st,vol,side,speed,30,high,offset,length,.01,.54)
 clip(str(src)+'_0',st+.47,vol*.295,-side,speed*.927,29,min(hi if False else high,578),offset,length,.085,.79)
# Local impact sounds
def knock(T,vol,pan,ratio=1):
 u=np.arange(17370)/R
 x=np.zeros(len(u))
 for j,f in enumerate([98,188,278,417,587,1123,1478,2770]):
  x+=(.76**j)*np.sin(TAU*u*ratio*(f+27*np.exp(-145*u)))*np.exp(-u*(24+7*j))
 x+=std(filt(rng.normal(size=len(u)),508,4721))*.19*np.exp(-87*u)
 put(x,T,vol,pan)
def drops(start,span,count,gain,pan,scale=1):
 for j in range(count):
  u=np.arange(2800)/R
  f=uni(500,2800)*scale
  x=np.sin(TAU*f*(u+.87*u*u))*np.exp(-u*uni(.053,.141)*f)*curve(u,.058,.046)
  put(x,start+uni(0,span),gain*uni(.28,1.),np.clip(pan+uni(-.45,.45),-.99,.99))
for j in range(100):drops(j*.265,.31,14,.011,uni(-.7,.7))
for beat in json.load(open('beats.json')):
 T=beat[3];typ=beat[4]
 if typ not in (408,640) or 7.2<T<7.42:continue
 loud=.74 if T<6.34 else 1.14 if T<11.51 else 1.
 p=.46 if 6.33<T<11.55 else -.19
 if typ==408:
  clip('2_0',T,.057*loud,p,uni(1.27,1.84),142,6030,0,.85)
  drops(T+.044,.66,88,.026*loud,p,.51)
  knock(T+.04,.024*loud,p,uni(.9,1.25))
  clip('5_2',T+.22,.028*loud,p-.15,uni(1.86,2.14),149,2872)
 else:
  clip('2_0',T-.024,.038*loud,p,uni(1.11,1.72),304,7325,.337,1.19)
  drops(T,.62,63,.022*loud,p,1.18)
for j,(start,offset) in enumerate([(1.,2.21),(2.87,.45),(5.69,2.93),(6.76,.9),(7.75,2.18),(10.78,3.19),(11.95,1.56),(13.63,2.19),(15.21,.85),(15.92,2.97),(18.34,1.23),(21.36,2.29)]):
 clip('4_0',start,.054 if 6.35<start<16.17 else .03,(-1)**j*.216,uni(.47,.81),89,4302,offset,.66,.025,.23)
for T in [4.51,6.99,7.89,11.28,13.34,15.61,16.07,16.167,16.51,16.61,19.97]:
 knock(T,.083 if T>15 else .05,uni(-.51,.51),uni(.79,1.71))
# Wave, loosened paddle and impact
clip('5_0',13.79,.086,.21,.77,39,14202)
clip('2_0',15.564,.075,-.08,.994,45,7965)
clip('2_0',16.584,.056,.537,1.29)
clip('2_0',16.766,.229,-.243,.874,37,15978)
clip('2_0',16.837,.122,-.52,.592,40,6034)
clip('5_2',16.74,.111,.225,1.296)
drops(17.09,.96,241,.046,-.18)
# Fade the bright ambience while the hood is below the surface
under=curve(t,17.34,17.87)*curve(t,19.58,19.253)
master=master*(1.-.934*under[:,None])+filt(master,22,251)*under[:,None]*1.19
drops(17.46,1.87,205,.032,-.26,.21)
clip('2_0',19.25,.1,-.23,1.17,84,9147,.134)
for j,T in enumerate([19.93,20.64,21.21,22.47,23.04,23.61,24.91,25.26]):
 clip('2_0',T,uni(.028,.054),-.223,uni(1.2,1.66),132,6310,uni(.14,.34),1.05)
 drops(T,.63,70,.024,-.19,.65)
master=filt(master,28)
master=.897*np.tanh(master*1.59/.897)
master*=(curve(t,0,.62)*curve(t,26.999,25.177))[:,None]
sf.write("storm.wav",master,R,subtype="PCM_24")
