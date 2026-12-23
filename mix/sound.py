"""Stereo sound design for the locked 60-second Sommer 2014 picture."""
import subprocess as sp
import numpy as np
from scipy import signal, ndimage
from scipy.io.wavfile import write

rate = 48000
n = 60*rate
rng = np.random.default_rng(2014)
tau = 2*np.pi


def clock(seconds):
    return np.arange(round(seconds*rate))/rate


def env(t, points):
    return np.interp(t, *zip(*points))


def db(level):
    return 10**(level/20)


def level(x):
    return x/max(1e-8,np.sqrt(np.mean(x*x)))


def band(x, lo, hi):
    return signal.sosfilt(signal.butter(2,[lo,hi],fs=rate,btype='bandpass',output='sos'),x)


def noise(t,lo,hi):
    return level(band(rng.normal(size=len(t)),lo,hi))


def fade(t, attack=.018, release=.05):
    return np.clip(np.minimum(t/attack,(t[-1]-t)/release),0,1)


def empty():
    return np.zeros((n,2),'f4')


def put(bus,start,x,pan=0):
    i=round(start*rate)
    a,b=max(0,-i),min(len(x),n-i)
    if a>=b:
        return
    angle=(np.asarray(pan)+1)*np.pi/4
    bus[i+a:i+b,0]+=(x*np.cos(angle))[a:b]
    bus[i+a:i+b,1]+=(x*np.sin(angle))[a:b]


def room(x,seconds,pre):
    out=empty()
    t=clock(seconds)
    for k in range(2):
        ir=noise(t,260,6300)*np.exp(-7*t/seconds)
        ir[:round(rate*pre)]=0
        ir/=np.linalg.norm(ir)
        out[:,k]=signal.oaconvolve(x[:,k],ir)[:n]
    return out


# Original phrase boundaries, picture cues and small inflection adjustments.
# Speed changes are confined to the individual clauses, leaving room for breath.
takes = {
 'B': [(0,2,.0,1.02,1.7),(2.21,5,2.25,1.025,1.2),(5.14,7.77,5.08,1.0,1.2),
       (7.89,8.85,7.89,1,1.1),(8.87,9.64,8.89,1,1),(9.65,11.2,9.62,1,1.2)],
 'part1':[(0,2.18,11.4,1,1.1),(2.31,4.62,13.93,.97,1),(4.62,6.1,16.49,.95,1),
          (6.1,7.16,18.05,1,1),(7.16,8.21,19.26,1,1.6),(8.21,10,20.44,.95,1),
          (10,11.69,22.4,.96,1.6)],
 'part2':[(0,.94,24.64,1,1.35),(.94,2.23,25.72,.97,1),(2.23,3.8,27.23,.96,1.1),
          (3.8,5.49,29.03,.96,1),(5.49,6.94,30.97,.94,1.6),(6.94,9.04,32.7,.94,1),
          (9.04,10.01,35.13,.97,1.2)],
 'part3':[(0,1.98,36.73,.95,1.3),(1.98,3.55,38.9,.97,1),(3.55,5.65,40.65,.97,1.6),
          (5.65,7.31,42.96,.97,1),(7.31,8.24,44.82,1,1.4),
          (8.24,10.08,45.83,.96,1.2),(10.08,11.84,47.82,.97,1.2)],
 'part4':[(0,2.47,50.08,.94,1.05),(2.47,4.85,52.92,.94,1.5),
          (4.85,6.62,55.6,.96,1.1),(6.62,7.45,58.24,.92,.6)]
}


def voice():
    spoken=empty()
    for name,edits in takes.items():
        raw=sp.check_output(['ffmpeg','-v','error','-i',name+'.m4a','-ac','1','-ar',str(rate),
                             '-f','f32le','-'])
        source=np.frombuffer(raw,'f4')
        for a,b,start,speed,accent in edits:
            x=source[round(a*rate):round(b*rate)]
            # Subtle lift into each thought, settling on the last syllable.
            u=np.linspace(0,1,len(x))
            bend=np.interp(u,[0,.17,.42,.67,.91,1],[.003,.022,.012,.0,-.025,-.019])
            pos=np.cumsum(1/(speed*(1+bend*accent)))
            y=np.interp(np.arange(int(pos[-1])),pos,x)
            t=np.arange(len(y))/rate
            gain=db(np.interp(t/t[-1],[0,.2,.6,1],[0,.65*accent,0,-.6]))
            put(spoken,start,y*gain*fade(t,.006,.009))
    # Ease the heavy low end and soften sharp sibilants from the mastered takes.
    x=spoken[:,0].astype(float)
    x=signal.sosfilt(signal.butter(2,77,fs=rate,btype='highpass',output='sos'),x)
    x=x-.24*band(x,88,205)+.18*band(x,260,740)
    hi=band(x,4800,10400)
    energy=np.sqrt(np.maximum(0,ndimage.uniform_filter1d(hi**2,960)))
    x-=hi*(.1+.36*np.clip((energy-.018)/.05,0,1))
    spoken[:]=x[:,None]
    return spoken+.058*room(spoken,.27,.016)


def motor(bus,start,end,cyl,keys,shifts,profile,pan):
    t=clock(end-start)
    at=t+start
    rpm=env(at,keys)
    throttle=np.ones_like(t)
    for shift in shifts:
        throttle-=.84*np.exp(-((at-shift)/.064)**2)
        q=clock(.23)
        hit=noise(q,75,210)*np.exp(-q*23)+.22*noise(q,480,2300)*np.exp(-q*32)
        put(bus,shift+.012,hit*fade(q,.004)*.8,pan)
    # Combustion orders per two crank rotations. Cylinder imbalance, intake
    # turbulence and varying manifold resonance prevent a steady oscillator tone.
    rpm*=1+.002*noise(t,2,12)+.003*noise(t,18,85)
    phase=np.cumsum(rpm/120)*tau/rate
    order={4:[(2,.5),(4,1),(6,.18),(8,.38),(12,.2),(16,.12)],
           8:[(2,.48),(3,.52),(5,.29),(7,.22),(8,.72),(10,.26),(16,.17),(24,.11)],
           6:[(2,.29),(3,.66),(6,1),(9,.35),(12,.4),(18,.16),(24,.07)]}[cyl]
    exhaust=np.zeros_like(t)
    for harmonic,power in order:
        drift=noise(t,3,44)
        exhaust+=power*(1+.18*drift)*np.sin(phase*harmonic+.24*drift+rng.uniform(0,tau))
    exhaust=np.tanh(.94*exhaust)
    pulse=(.84+.44*exhaust)*noise(t,66,680)
    growl=band(exhaust,65,880)+.34*pulse+.066*noise(t,800,2300)
    body=level(growl)*throttle*env(at,profile)*fade(t,.35,.4)
    put(bus,start,body,pan)


def passby(bus,centre,width,direction,power):
    t=clock(width*6)
    u=t/width-3
    pan=.9*direction*np.tanh(u*1.35)
    rush=noise(t,90,760)+.35*noise(t,790,3200)
    doppler=np.cumsum(194-54*np.tanh(2*u))*tau/rate
    sound=rush+.47*np.sin(doppler)+.25*np.sin(2*doppler)
    put(bus,centre-3*width,power*fade(t)*sound/(1+u*u),pan)


def autobahn():
    fx=empty()
    t=clock(60)
    surface=env(t,[(0,.03),(2,.18),(4.25,.42),(8,.32),(9,.53),(11,.28),
                   (16,.44),(16.7,.22),(19,.15),(21,.34),(32,.25),(34,.49),
                   (37,.28),(41,.37),(50,.28),(54,.52),(57,.33),(58,.04),(60,.04)])
    for side in (-.87,.87):
        road=noise(t,100,460)+.52*noise(t,450,1900)+.16*noise(t,2100,6700)
        put(fx,0,road*(1+.12*noise(t,.7,3))*surface*fade(t,.3,.2),side)
    motor(fx,1.7,22,4,[(1.7,2900),(6,4800),(7.82,5750),(8,4120),(10,5170),
          (13.7,6010),(13.9,4230),(16.7,5450),(20,4900)], [7.89,13.78],
          [(1.7,0),(4,.38),(5,.85),(6.8,.29),(8.35,.8),(10,.33),(12,.58),
           (13.7,1),(15,.4),(16.6,.78),(17,.25),(19.3,.07)],-.14)
    motor(fx,19,43,8,[(19,3650),(23,5700),(24.39,6240),(24.58,4530),(30,6100),
          (33,6750),(35.9,7680),(36.13,5240),(39,5520),(43,4900)],[24.48,36],
          [(19,0),(21,.28),(22.5,.67),(23,.47),(24.4,1.06),(26,.47),(29,.66),
           (31,.39),(33,.61),(36,1.29),(37,.38),(41,.12)],.19)
    motor(fx,37.3,58.1,6,[(37.3,3250),(41.97,6250),(42.17,4390),(46,5640),
          (49.72,6360),(49.87,4400),(53,5840),(56.4,6820),(58,5200)],[42.05,49.8],
          [(37.3,.01),(40,.45),(42,1.12),(43,.4),(46,.64),(48,.32),
           (49.8,.96),(51,.51),(54,.64),(56.7,1.2),(57.9,0)],-.12)
    for a,d,s,p in [(2.66,.25,-1,.86),(4.32,.22,1,.6),(10.52,.17,-1,1.47),
                    (16.56,.31,1,.9),(22.53,.21,-1,.78),(29.2,.26,1,.55),
                    (36.33,.24,-1,1.9),(41.94,.27,1,1.82),(52.7,.19,-1,.74),
                    (56.71,.38,-1,1.15),(59.77,.16,1,1.22)]:
        passby(fx,a,d,s,p)
    for at in (7.9,13.8,42.06,49.81):
        q=clock(.58)
        put(fx,at,.38*noise(q,1700,5300)*np.exp(-6*q)*fade(q,.02),.3)
    return fx


def pitch(midi):
    return 440*2**((midi-69)/12)


def score():
    # Original 120 BPM summer house cue. Start with filtered keys, bring in
    # drums at four seconds and pull them out for the rear-view reveals.
    keys,kit,bass=empty(),empty(),empty()
    changes=[(30,[57,61,64,68]),(26,[54,57,61,64]),
             (33,[57,59,61,64]),(28,[56,59,62,66])]
    for bar in range(29):
        start=bar*2
        root,chord=changes[(bar-2)%4]
        q=clock(2.9)
        for j,m in enumerate(chord):
            theta=tau*q*pitch(m)
            pad=sum(np.sin(theta*a+.28*np.sin(tau*q*.45+j)) for a in (.997,1.003))
            pad+=.28*np.sin(2*theta+.2)
            put(keys,start+.012*j,pad*fade(q,.28,.86)*.091,(-1)**j*.67)
        for k,pos in enumerate((0,.375,.75,1.25,1.625)):
            q=clock(.85)
            m=chord[[2,3,1,0,2][k]]+12
            if k==4 and bar%2:
                m=chord[1]+12
            theta=tau*q*pitch(m)
            bell=np.sin(theta+.85*np.sin(2*theta)*np.exp(-7*q))+.16*np.sin(2.001*theta)
            put(keys,start+pos,bell*fade(q,.007,.32)*np.exp(-q*5)*.51,(-1)**k*.32)
        if bar in [0,1,9,10,19,28]:
            continue
        for k in range(4):
            beat=start+k*.5
            q=clock(.44)
            kick=np.sin(tau*(51*q+2.9*(1-np.exp(-q*44))))*np.exp(-q*10)
            put(kit,beat,1.5*kick*fade(q,.001,.1))
            q=clock(.27)
            f=pitch(root+12*(k==3))
            ph=tau*f*q
            low=.89*np.sin(ph)+.28*np.sin(ph*2)+.18*np.sin(ph*3)
            put(bass,beat+.21,low*fade(q,.026,.092)*.76)
            if k%2:
                q=clock(.21)
                clap=noise(q,920,6500)
                hit=sum(np.exp(-np.maximum(q-d,0)*90)*(q>d) for d in (0,.011,.021))
                put(kit,beat+.004,.38*clap*(hit+.33*np.exp(-17*q))*fade(q,.003),.1)
            q=clock(.19)
            put(kit,beat+.25,noise(q,6600,12400)*.27*np.exp(-22*q)*fade(q,.002),-.23)
            if bar>=12:
                put(kit,beat+.132,noise(q,5200,10200)*.16*np.exp(-43*q)*fade(q,.001),.32)
    t=clock(60)
    duck=.65+.35*np.minimum(1,(t%.5)/.18)
    keys=keys+room(keys,1.5,.04)*.38
    keys+=np.roll(keys[:,::-1],round(.375*rate),axis=0)*.24
    return (keys*duck[:,None]+kit+bass)*env(t,[(0,0),(.33,.51),(3.8,.7),(4,1),
            (18,1),(19.3,.28),(21.7,.58),(22,1),(35.5,.78),(38,.45),(40,1),
            (55.9,1),(57.65,.08),(58,0)])[:,None]


def save(name,x):
    assert x.shape==(n,2) and np.isfinite(x).all()
    write(name+'.wav',rate,(np.clip(x,-1,1)*32767).astype('<i2'))


def print_mix(name,tracks):
    # Integrated loudness correction with a lookahead ceiling before AAC.
    mix=sum(tracks)
    audio=mix.astype('f4').tobytes()
    args=['ffmpeg','-hide_banner','-y','-f','f32le','-ac','2','-ar',str(rate),'-i','-']
    import json
    report=sp.run(args+['-af','loudnorm=I=-12:TP=-1.5:LRA=7:print_format=json',
                        '-f','null','-'],input=audio,stderr=sp.PIPE,check=True)
    stats,_=json.JSONDecoder().raw_decode(report.stderr.decode().split('[Parsed_loudnorm')[-1].split(']',1)[1].strip())
    gain=-12-float(stats['input_i'])
    filters=f'volume={gain}dB,aresample=96000,alimiter=limit=0.82:attack=4:release=90:level=false:latency=true,aresample=48000,apad=whole_len={n},atrim=end_sample={n}'
    sp.run(args+['-loglevel','error','-af',filters,'-c:a','aac','-b:a','256k',name+'.m4a'],
           input=audio,check=True)
    sp.run(['ffmpeg','-v','error','-y','-i','final.mp4','-i',name+'.m4a',
            '-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',name+'.mp4'],check=True)


if __name__=='__main__':
    spoken=voice()
    # Make room for consonants while letting the cars come up in each gap.
    speech=ndimage.maximum_filter1d(abs(spoken[:,0]),size=7200)
    speech=ndimage.uniform_filter1d(np.clip(speech/.18,0,1),size=6900)
    road=level(autobahn())*db(-25.5-5.8*speech[:,None])
    music=level(score())*db(-22.8-4.1*speech[:,None])
    spoken=level(spoken)*db(-16)
    save('voice',spoken)
    save('cars',road)
    save('music',music)
    print_mix('Sommer-2014',[spoken,road,music])
    print_mix('Autobahn',[spoken,road])
