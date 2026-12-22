import numpy as np
from graphics import cue


def unit(v):
    return v/np.linalg.norm(v)


def camera(t):
    # Vertical field of view, position and aim in metres relative to the Golf.
    cuts = [0,2,cue('unterwegs'),cue('Golf')-.38,cue('Zwei'),10]
    shots = [
        ((-6,-88,110),(-4,-31,30),(-4,19,0),(-1,6,0),62),
        ((-1,-23,14),(.8,-9,4),(.1,5,0),(0,1.5,.4),58),
        ((2.5,-7.2,1.28),(1.35,-5.7,.74),(0,0,.66),(0,-.7,.68),58),
        ((-1.6,6.6,1.2),(.48,5.7,.74),(0,.6,.7),(0,1.5,.68),56),
        ((3.55,2.4,.74),(2.77,.25,.42),(.76,1.05,.69),(.78,1.25,.48),55)]
    i = max(j for j in range(5) if t>=cuts[j])
    f = (t-cuts[i])/(cuts[i+1]-cuts[i])
    a,b,c,d,angle = shots[i]
    if i==0:
        f=1-(1-f)**1.55
    eye = np.array(a)*(1-f)+np.array(b)*f
    target = np.array(c)*(1-f)+np.array(d)*f
    forward = unit(target-eye)
    right = unit(np.cross(forward,[0,0,1]))
    up = np.cross(right,forward)
    view = np.eye(4)
    view[:3,:3] = [right,up,-forward]
    view[:3,3] = -view[:3,:3] @ eye
    focal = 1/np.tan(np.deg2rad(angle)*.5)
    projection = np.array([[focal*16/9,0,0,0],[0,focal,0,0],
                           [0,0,-1.00008,-.2],[0,0,-1,0]])
    return eye,projection@view,i
