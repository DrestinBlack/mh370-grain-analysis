"""An integer translation with no cropping proves that the two histories can be pixel-identical."""
import numpy as np
rng=np.random.default_rng(217)
h,w=80,120
cloud=rng.integers(20,140,(h,w))
foreground=np.zeros((h,w),dtype=int)
foreground[37:44,55:66]=70
grain=rng.integers(-12,13,(h,w))
shift=(13,-21)
def warp(x,shift):return np.roll(x,shift,axis=(0,1))
scene=cloud+warp(foreground,shift)
stabilized=warp(scene,tuple(-v for v in shift))
restored=warp(stabilized+grain,shift)
layer_render=cloud+warp(foreground+grain,shift)
print('Largest difference in output pixel values:',np.abs(restored-layer_render).max())
