"""Tileable multiscale variation for polished stone, oak cladding and textile."""
import numpy as np
from PIL import Image

def make_surface(path):
    n=1024
    rng=np.random.default_rng(2624)
    def noise(nx,ny):
        grid=rng.random((ny,nx),dtype=np.float32)-.5
        def interp(a,axis,m):
            p=np.arange(n)*m/n
            b=p.astype('i')
            w=(p-b).astype('f')
            w=w*w*(3-2*w)
            if not axis:w=w[:,None]
            return np.take(a,b,axis)*(1-w)+np.take(a,(b+1)%m,axis)*w
        return interp(interp(grid,0,ny),1,nx)
    def norm(a):
        return np.clip(128+(a-np.mean(a))*(45/a.std()),0,255).astype('uint8')
    grit=noise(1024,1024)
    stone=sum(noise(i,i) for i in (6,16,32,79,252,512))+grit*1.5
    rings=noise(5,3)*5+noise(8,5)*1.5+noise(28,4)*.8
    wood=noise(124,3)*.8+noise(42,4)+noise(208,8)*.42+noise(11,4)*1.2
    wood+=np.sin(np.arange(n)*(np.pi*2*97/n)+rings*1.6)*.31+grit*.31
    Image.fromarray(np.stack([norm(stone),norm(wood),norm(grit)],axis=-1)).save(path,compress_level=2)
