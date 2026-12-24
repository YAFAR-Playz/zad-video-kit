"""How he moves. Poses are targets; springs carry him there, so weight, overshoot and follow-through come from physics.
He stays on his spot and faces the viewer. Eyes move first, then the body, then the arms, then the headphones."""
import numpy as np
from star import REST
HZ=240
W=dict(look=(46,1.),blink=(60,1.),brow=(26,.75),worry=(20,.9),smile=(20,.9),wide=(30,.9),mouth=(60,1.),tilt=(13,.55),lean=(13,.6),squash=(17,.45),nod=(20,.6),bob=(15,.6),hop=(1,1),lag=(1,1))
LEAD=dict(look=.10,blink=.1,brow=.05,tilt=.03)                      # seconds ahead of the arms
def flat(p):
    q={**REST,**p}; o={}
    for k,v in q.items():
        if k in 'LR': continue
        if isinstance(v,tuple): o[k+'0'],o[k+'1']=v
        else: o[k]=v
    for s in 'LR':
        for k,v in {**REST[s],**q[s]}.items(): o[s+'.'+k]=v
    return o
VOW=dict(a=(.95,.35),e=(.5,.6),i=(.42,.75),o=(.8,-.75),u=(.5,-.9),y=(.4,.6),w=(.25,-1),r=(.35,-.4),l=(.4,.2),m=(0,0),b=(0,0),p=(0,0),f=(.12,.3),v=(.12,.3))
def mouth_track(words,env,T):
    """words: (text,start,end). The spelling picks the shape, the recording's loudness picks how far it opens."""
    n=int(T*HZ); o=np.zeros(n); w=np.zeros(n)
    for tx,a,b in words:
        c=[ch for ch in tx.lower() if ch.isalpha()]; 
        if c[-1]=='e' and len(c)>3: c=c[:-1]
        for i,ch in enumerate(c):
            i0,i1=int((a+(b-a)*i/len(c)-.03)*HZ),int((a+(b-a)*(i+1)/len(c)-.03)*HZ); v=VOW.get(ch,(.28,.25)); o[max(i0,0):i1],w[max(i0,0):i1]=v
    t=np.arange(n)/HZ; e=np.interp(t,np.arange(len(env))/100,env); return o*np.clip(e*2.1,0,1),w
class Act:
    def __init__(s,keys,T,words=(),env=None,jumps=(),accents=(),blinks=()):
        """keys: (time,pose). jumps: (time,height). accents: times of stressed words, each a small nod with raised brows."""
        ks=[(k[0],flat(k[1])) for k in keys]; n=int(T*HZ); t=np.arange(n)/HZ; s.d={}; s.txt={}; s.n=n
        for c in ks[0][1]:
            vals=[k[1][c] for k in ks]
            if c.endswith('.hand') or c.endswith('.rot'): s.txt[c]=[(k[0]+(.10 if i else 0),v) for i,(k,v) in enumerate(zip(ks,vals))]; continue
            base=c.rstrip('01'); w,z=W.get(base,(17 if c[0]=='L' else 18,.62)); lead=LEAD.get(base,0); arm='.' in c
            tg=np.full(n,float(vals[0]))
            for (k0,_),v0,v1 in zip(ks[1:],vals,vals[1:]):
                i=int(max(k0-lead,0)*HZ); tg[i:]=v1
                if arm and v1!=v0: j=int(max(k0-.13,0)*HZ); tg[j:i]=v0-.16*(v1-v0)      # wind-up the other way first
            s.d[c]=[tg,w,z]
        # body dips just before every big gesture and rises with it
        for i,(k,p) in enumerate(ks[1:]):
            q=ks[i][1]; big=min(max(abs(p['L.a']-q['L.a']),abs(p['R.a']-q['R.a']))/110,1)
            a,b,c=(int(max(k+x,0)*HZ) for x in (-.15,.02,.16)); s.d['squash'][0][a:b]+=.055*big; s.d['squash'][0][b:c]-=.04*big
        for a in accents: i=int(a*HZ); s.d['squash'][0][i:i+24]+=.022; s.d['nod'][0][i:i+30]-=1.; s.d['brow'][0][i:i+50]+=.45
        for a in blinks: i=int(a*HZ); s.d['blink'][0][i:i+18]=1.25
        if env is not None:
            o,wd=mouth_track(words,env,T); s.d['mouth'][0][:]=np.maximum(s.d['mouth'][0],o); on=o>.03; s.d['wide'][0][on]=wd[on]
        hop=np.zeros(n)
        for a,h in jumps:
            f=2*np.sqrt(2*h/2600); u=t-a; m=(u>=0)&(u<f); hop[m]=np.maximum(hop[m],2600/2*u[m]*(f-u[m]))   # gravity, not easing
            i0,i1,i2=int((a-.20)*HZ),int(a*HZ),int((a+f)*HZ); s.d['squash'][0][max(i0,0):i1]+=.15; s.d['squash'][0][i1:i1+20]-=.10; s.d['squash'][0][i2:i2+22]+=.17
        for c,(tg,w,z) in list(s.d.items()):
            if c in('hop','lag'): continue
            x=np.empty(n); p=tg[0]; v=0.; h=1/HZ
            for i,g in enumerate(tg.tolist()): v+=(w*w*(g-p)-2*z*w*v)*h; p+=v*h; x[i]=p
            s.d[c]=x
        s.d['hop']=hop; s.d['squash']=s.d['squash']+.007*np.sin(t*2.6)                             # breathing only
        tv=np.gradient(s.d['tilt'],1/HZ); vy=np.gradient(hop,1/HZ); lag=np.empty(n); p=v=0.
        for i,g in enumerate((-.03*tv).tolist()): v+=(20*20*(g-p)-2*.3*20*v)/HZ; p+=v/HZ; lag[i]=p
        s.d['lag']=lag
    def at(s,t):
        x=min(max(t*HZ,0),s.n-1.001); i=int(x); f=x-i; c={k:float(v[i]*(1-f)+v[i+1]*f) for k,v in s.d.items()}
        for k,l in s.txt.items(): c[k]=[v for a,v in l if t>=a or a==l[0][0]][-1]
        o=dict(look=(c['look0'],c['look1']),L={},R={})
        for k,v in c.items():
            if '.' in k: o[k[0]][k[2:]]=v
            elif k not in('look0','look1'): o[k]=v
        for q in 'LR': o[q]['r']=min(max(o[q]['r'],.3),1.0)
        o['blink']=max(o['blink'],0); o['squash']=min(max(o['squash'],-.13),.13); return o
