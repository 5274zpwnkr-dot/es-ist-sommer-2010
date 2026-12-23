import os
import subprocess as sp
import sys
import time
from pathlib import Path
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from graphics import overlay, cue
from highway import highway
from camera import camera

ctx = gl.create_standalone_context(backend='egl')
ctx.enable(gl.DEPTH_TEST)
program = ctx.program(vertex_shader=Path('scene.vert').read_text(),
                      fragment_shader=Path('scene.frag').read_text())
full = os.getenv('SOMMER_FULL')=='1'
scale = 2 if full and '--proof' not in sys.argv else 1
w,h = 540*scale,960*scale
buffer = ctx.simple_framebuffer((w,h),components=3,samples=4)
resolved = ctx.simple_framebuffer((w,h),components=3)
buffer.use()
prefixes = ('','audi','turbo') if full else ('',)
layers = [np.load(p+'textures.npy') for p in prefixes]
textures = np.concatenate(layers)
del layers
atlas = ctx.texture_array((1024,1024,len(textures)),4,textures.tobytes())
atlas.build_mipmaps()
atlas.use(1)
program['maps']=1
noise = ctx.texture((256,256),1,np.random.default_rng(42).bytes(256*256))
noise.build_mipmaps()
noise.use(0)
program['grain']=0


def geometry(data):
    return ctx.vertex_array(program,[(ctx.buffer(data.tobytes()),'3f 3f 3f 1f 3f 3f',
                                       'pos','norm','rgb','kind','hub','uv')])


road = geometry(highway())
mesh = np.load('car.npy')
hero = geometry(mesh)
models = [hero]
base = 0
for i,prefix in enumerate(prefixes[1:]):
    base += len(np.load(prefixes[i]+'textures.npy',mmap_mode='r'))
    body = np.load(prefix+'car.npy')
    body[body[:,15]>=0,15] += base
    models.append(geometry(body))
del textures
# Use the actual Golf body for distant traffic too.
traffic = geometry(mesh[np.isin(mesh[:,9],[2,3,4,6]) | (mesh[:,12]>0)])
palette = [(1,.99,.96),(.8,.083,.045),(.18,.24,.32),(.6,.64,.68),(.07,.1,.16),(.12,.36,.68)]
palette += [(.035,.36,.91),(.91,.935,.94)]
speed = 230/3.6


def draw(obj,move,sign,color,spin,yaw=0):
    program['yaw'].value=yaw
    program['move'].value=tuple(move)
    program['signY'].value=sign
    program['paint'].value=palette[color]
    program['spin'].value=spin
    obj.render()


def project(matrix,point):
    x,y,z,q = matrix @ [*point,1]
    return (x/q+1)*w/2,(1-y/q)*h/2,q


def lights(image,matrix):
    bloom = Image.new('RGB',(w,h))
    pen = ImageDraw.Draw(bloom)
    for s in (-1,1):
        x,y,q = project(matrix,(s*.59,2.025,.696))
        r = 28/q
        pen.ellipse((x-r*1.6,y-r,x+r*1.6,y+r),fill=(160,213,255))
        pen.ellipse((x-r*.72,y-r*.72,x+r*.72,y+r*.72),fill='white')
    result = np.asarray(image).astype('f4') + np.asarray(bloom)*.96
    for radius,weight in [(6,.82),(20,1.3)]:
        result += np.asarray(bloom.filter(ImageFilter.GaussianBlur(radius)))*weight
    return Image.fromarray(result.clip(0,255).astype('u1'))


def sample(t,eye,vp,shot):
    buffer.clear(.55,.75,.98)
    offset = speed*t
    cars = [(0.,0.,0.)]
    for j in range(1,16):
        if j<9:
            x = 3.7 if j%2 else 7.4
            y = (j*58+23-(speed-(34 if j%2 else 25))*t+90)%470-90
        else:
            x = -8-3.7*(j%3)
            y = (j*71-(speed+36)*t+125)%500-125
        cars.append((x,y,0.))
    program['cars'].write(np.array(cars,'f4').tobytes())
    program['eye'].value=tuple(eye)
    program['vp'].write(vp.T.astype('f4').tobytes())
    program['travel'].value=offset
    program['clock'].value=t
    draw(hero,cars[0],-1,0,offset/.32)
    for j,pos in enumerate(cars[1:],1):
        x,y,q = project(vp,pos)
        pad=3800/max(q,1)
        if q>0 and -pad<x<w+pad and -pad<y<h+pad and q<290:
            draw(traffic if q>32 else hero,pos,-1 if j<9 else 1,j%5+1,t*100)
    draw(road,(0,-offset,0),1,0,0.)
    ctx.copy_framebuffer(resolved,buffer)
    return np.frombuffer(resolved.read(components=3,alignment=1),'u1').reshape(h,w,3)[::-1]


def frame(t):
    eye,vp,shot = camera(t)
    count = [1,2,4,3,10][shot]
    # Temporal supersampling over a 120 degree shutter interval.
    pixels = np.mean([sample(t+((j+.5)/count-.5)/90,eye,vp,shot)
                      for j in range(count)],axis=0,dtype=np.float32)
    image = Image.fromarray(pixels.astype('u1'))
    if shot==3:
        image = lights(image,vp)
    overlay(image,t)
    return image


if __name__=='__main__':
    start = time.monotonic()
    if '--proof' in sys.argv:
        for i,t in enumerate([.6,1.7,2.9,cue('unterwegs')+.25,cue('Golf')+.2,cue('Zwei')+.3,9.8]):
            frame(t).save(f'proof{i}.jpg',quality=95)
    else:
        encoder = sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
                            '-s','540x960','-r','30','-i','-','-i','voice.wav','-c:v','libx264',
                            '-preset','fast','-crf','16','-pix_fmt','yuv420p','-c:a','aac',
                            '-b:a','192k','-movflags','+faststart','preview.mp4'],stdin=sp.PIPE)
        for i in range(300):
            encoder.stdin.write(frame(i/30).tobytes())
            if i%30==0:
                print(i,time.monotonic()-start,flush=True)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('Encoding failed')
    Path('seconds.txt').write_text(str(round(time.monotonic()-start,2)))
