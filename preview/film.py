"""Full-resolution film and a lower resolution camera review pass."""
import os
import sys
import subprocess as sp
from bisect import bisect_right
from math import sin, cos, pi
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

os.environ['SOMMER_FULL']='1'
import render as r
from direction import setup, track, cuts, smooth, s, first, second
from graphics import final_overlay

w,h = r.w,r.h
proof = '--proof' in sys.argv
# Headlamp position for each model, relative to its centre.
lamps = [(.59,2.025,.696),(.615,2.198,.655),(.645,1.916,.688)]


def positions(t,focus):
    here = track(t)
    travel = t*r.speed+here[focus,1]
    here[:,1] -= here[focus,1].copy()
    cars = list(here)
    for j in range(1,14):
        if j<=6:
            # Keep the middle lane clear for the two passing manoeuvres.
            middle = j in (1,3,5)
            x = 3.7 if middle else 7.4
            y = j*58+23+(34 if middle else 25)*t-travel
            if not middle:
                y=(y+135)%420-135
            if middle and y<-160:
                y=-610
        else:
            x = -8-3.7*(j%3)
            y = (j*71-travel-36*t+125)%500-125
        cars.append((x,y,0.))
    if t>=cuts[-2]:
        cars[-1] = (0.,-34+20*smooth((t-cuts[-2])/(60-cuts[-2])),0.)
    return travel,np.array(cars)


def draw_scene(t,eye,vp,focus,section):
    r.buffer.clear(.55,.75,.98)
    travel,cars = positions(t,focus)
    p = r.program
    p['cars'].write(cars.astype('f4').tobytes())
    p['eye'].value=tuple(eye)
    p['vp'].write(vp.T.astype('f4').tobytes())
    p['travel'].value=travel
    p['clock'].value=t
    for i,pos in enumerate(cars):
        if i==1 and t<s[28] or i==2 and t<first-.1:
            continue
        x,y,q = r.project(vp,pos)
        pad=4700*r.scale/max(q,1)
        if i==focus or (q>-2 and -pad<x<w+pad and -pad<y<h+pad and q<295):
            if i==15 and t>=cuts[-2]:
                p['silhouette'].value=1
                r.draw(r.models[1],pos,-1,4,travel/.335)
                p['silhouette'].value=0
            elif i<3:
                yaw = -(track(t+.01)[i,0]-track(t-.01)[i,0])/.02/r.speed
                r.draw(r.models[i],pos,-1,[0,6,7][i],(travel+pos[1])/[.32,.335,.345][i],yaw)
            else:
                r.draw(r.traffic if q>32 else r.hero,pos,-1 if i<=8 else 1,i%5+1,t*100)
    # Recentre the finite roadside only at a cut.
    start = cuts[section]
    block = round((r.speed*start+track(start)[focus,1])/540)*540
    r.draw(r.road,(0,block-travel,0),1,0,0.)
    r.ctx.copy_framebuffer(r.resolved,r.buffer)
    return np.frombuffer(r.resolved.read(components=3,alignment=1),'u1').reshape(h,w,3)[::-1]


def flare(frame,vp,point,amber=False,power=1.):
    x,y,q = r.project(vp,point)
    if q<1 or x<0 or x>=w or y<0 or y>=h:
        return
    rad = max(1.7*r.scale,60*r.scale/q*.55)
    limit = int(rad*12)
    l,u = max(0,int(x)-limit),max(0,int(y)-limit)
    right,bottom = min(w,int(x)+limit),min(h,int(y)+limit)
    dy,dx = np.ogrid[u:bottom,l:right]
    a,b = (dx-x)/rad,(dy-y)/rad
    energy = (1.45*np.exp(-(.44*a*a+b*b))+.53*np.exp(-.052*(a*a+b*b))
              +.29*np.exp(-.019*a*a-7*b*b))
    area = frame[u:bottom,l:right]
    if amber:
        tint = np.array([255,121,4])
        area *= 1-np.minimum(1.,energy*1.35)[:,:,None]
        energy = np.minimum(1.15,energy*1.6)
    else:
        tint = np.array([150,218,255])
    area += (power*energy)[:,:,None]*tint


def headlights(frame,t,eye,vp,focus):
    _,cars = positions(t,focus)
    for i,(dx,dy,z) in enumerate(lamps):
        x,y,_ = cars[i]
        if i!=focus and not (i==1 and s[33]<=t<s[39] or i==2 and first+.28<=t<s[65]):
            continue
        if eye[1]-y < dy+.14 or abs(eye[0]-x)>(eye[1]-y)*.95:
            continue
        for sign in (-1,1):
            flare(frame,vp,(x+sign*dx,y+dy,z))
        if (i==1 and s[33]<=t<s[58] or i==2 and first+.28<=t<s[69]) and (t*1.5)%1<.52:
            flare(frame,vp,(x-dx-.113,y+dy-.04,z-.052),True)
    if t>=cuts[-2]:
        f = smooth((t-cuts[-2])/(60-cuts[-2]))
        for side in (-1,1):
            flare(frame,vp,(.62*side,-31.8+20*f,.66),power=2.6+f*3.1)


def frame(t):
    section = bisect_right(cuts,t)-1
    eye,vp,focus,count = setup(t)
    if proof:
        count = 1
    pixels = np.zeros((h,w,3),'f4')
    for j in range(count):
        pixels += draw_scene(t+((j+.5)/count-.5)/90,eye,vp,focus,section)
    pixels /= count
    headlights(pixels,t,eye,vp,focus)
    image = Image.fromarray(pixels.clip(0,255).astype('u1'))
    final_overlay(image,t)
    return image


def review():
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        for index,f in enumerate((.1,.61,.94)):
            im = frame(a+(b-a)*f)
            im.resize((270,480),Image.Resampling.LANCZOS).save(f'still{j:02d}-{index}.jpg',quality=92)


def encode(part):
    count = 180
    encoder = sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
                        '-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264',
                        '-preset','veryfast','-crf','15','-pix_fmt','yuv420p',
                        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                        '-vf','scale=out_color_matrix=bt709',f'film{part}.mp4'],stdin=sp.PIPE)
    for i in range(count*part,count*(part+1)):
        encoder.stdin.write(frame(i/30).tobytes())
        if i%30==0:
            print(i,flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Encoding failed')


if __name__=='__main__':
    if proof:
        review()
    else:
        encode(int(sys.argv[1]))
