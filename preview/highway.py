import numpy as np
from math import sin, cos, pi
from random import Random


def highway():
    rng = Random(2014)
    data = []

    def quad(a,b,c,d,normal,color,k):
        for p in (a,b,c,c,d,a):
            data.append((*p,*normal,*color,k,0,0,0,0,0,-1))

    white = (1,1,1)
    up = (0,0,1)
    quad((-1400,-1400,0),(1400,-1400,0),(1400,1400,0),(-1400,1400,0),up,white,11)
    for s in (-1,1):
        for dist in (1.13,16.9):
            x = -4+s*dist
            metal = (.76,.81,.86)
            for y in range(-640,1300,4):
                quad((x-.08,y,0),(x+.08,y,0),(x+.08,y,.7),(x-.08,y,.7),(0,1,0),(.46,.51,.56),12)
                quad((x,y-.08,0),(x,y+.08,0),(x,y+.08,.73),(x,y-.08,.73),(1,0,0),(.48,.51,.55),12)
            for j in range(6):
                a = x+.046*(j%2)
                b = x+.046*((j+1)%2)
                z = .35+j*.067
                quad((a,-680,z),(a,1300,z),(b,1300,z+.067),(b,-680,z+.067),
                     (.75,0,.66*(-1)**j),metal if j%2==0 else (.44,.51,.58),12)
            for y in range(-650,1300,50):
                for a,b,color in [(0,.68,white),(.68,.94,(.08,.09,.11)),(.94,1.04,white),(.75,.86,white)]:
                    w = .032 if a==.75 else .087
                    q = y-.005 if a==.75 else y
                    quad((x-w,q,a),(x+w,q,a),(x+w,q,b),(x-w,q,b),up,color,12)
        # Layered crowns with irregular silhouettes and sun-facing facets.
        for y in range(-620,1250,4):
            for row in range(2):
                x = -4+s*(rng.uniform(21,27)+row*8)
                cy = y+rng.uniform(-2,2)
                h = rng.uniform(5,12)+row*4+2*sin(.04*y)
                r = rng.uniform(2.8,5.1)
                quad((x-.29,cy,0),(x+.29,cy,0),(x+.15,cy,h*.64),(x-.15,cy,h*.64),
                     (0,1,0),(.25,.2,.13),12)
                tint = rng.uniform(.72,1.28)
                rings = []
                for z,rad in [(.08,.38),(.4,1),(.78,.82),(1,.19)]:
                    ring = []
                    for j in range(8):
                        theta = j*pi/4
                        radius = r*rad*rng.uniform(.78,1.24)
                        ring.append((x+radius*cos(theta),cy+radius*sin(theta),h*(z+rng.uniform(-.085,.085))))
                    rings.append(ring)
                for k in range(3):
                    for j in range(8):
                        a,b = rings[k:k+2]
                        u = (j-.5)*pi/4
                        level = tint*(.6+.24*k)
                        quad(a[j-1],a[j],b[j],b[j-1],(cos(u),sin(u),k-.75),
                             (.205*level,.365*level,.135*level),13)
    for a,b in [((-1150,-1150),(1150,-1150)),((1150,-1150),(1150,1150)),
                ((1150,1150),(-1150,1150)),((-1150,1150),(-1150,-1150))]:
        quad((*a,-10),(*b,-10),(*b,1250),(*a,1250),up,white,10)
    quad((-1150,-1150,1250),(1150,-1150,1250),(1150,1150,1250),(-1150,1150,1250),up,white,10)
    return np.array(data,'f4')
