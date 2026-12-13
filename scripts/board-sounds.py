"""Generate short board cues without adding any work to the animation loop."""
import numpy as np
import subprocess

rate=44100
def export(name,track):
    clip=np.tanh(track)
    clip=(clip/np.max(abs(clip))*.72).astype('<f4')
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(rate),'-ac','1','-i','-',
        '-b:a','128k','public/sfx/'+name+'.mp3'],input=clip.tobytes(),check=True)

def strike(time,at,f,decay):
    t=np.maximum(time-at,0)
    return np.sin(2*np.pi*f*t)*np.exp(-t/decay)*(1-np.exp(-1800*t))

time=np.arange(int(rate*1.25))/rate
notes=np.zeros_like(time)
for i,f in enumerate([523.25,659.25,783.99,1046.5,1318.5]):
    at=i*.081
    notes+=strike(time,at,f,.146)+.23*strike(time,at,f*2.02,.084)+.25*strike(time,at+.102,f,.096)
export('double',notes*.58)
wood=np.zeros_like(time)
noise=np.random.default_rng(20).normal(size=len(time))
for i,(at,f) in enumerate([(0,258),(.17,407),(.49,272),(.665,432)]):
    t=time-at
    wood+=.3*noise*np.exp(-np.maximum(t,0)*197)*(t>0)
    for harmonic,gain,d in [(1,.8,.047),(1.75,.45,.03),(3.13,.55,.025),(5.17,.24,.022),(8.07,.1,.04)]:
        wood+=gain*strike(time,at,f*harmonic,d)
    wood+=.12*strike(time,at+.035,2*f,.025)
wood+=.25*strike(time,.838,1046.5,.08)+.12*strike(time,.84,1568,.092)
export('hammer',wood)
