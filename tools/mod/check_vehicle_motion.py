"""Check skin weights and looping animation in the exported SPM mechanisms.

The official Blender importer reads geometry only. Inspect native animation
records consumed by the game instead of assuming it imports an animation rig.
"""
from pathlib import Path
import math
import struct

CODE=Path(__file__).resolve().parents[2]

def animation(path):
    data=path.read_bytes()
    offset=0
    def read(fmt):
        nonlocal offset
        result=struct.unpack_from('<'+fmt,data,offset)
        offset+=struct.calcsize('<'+fmt)
        return result[0] if len(result)==1 else result
    def skip(size):
        nonlocal offset
        offset+=size
    def string():
        nonlocal offset
        length=read('B')
        value=data[offset:offset+length].decode()
        offset+=length
        return value
    assert read('H')==20563
    assert read('B')&7==1,'Mechanism is not skinned SPM'
    flags=read('B')
    skip(24)
    materials=[(string(),string()) for _ in range(read('H'))]
    assert read('H')==1
    influenced=set()
    for _ in range(read('H')):
        vertices,indices,material=read('I'),read('I'),read('H')
        for vertex in range(vertices):
            skip(12)
            if flags&1: skip(4)
            if flags&2:
                color=read('B')
                assert color in (128,255)
                if color==255: skip(3)
            if materials[material][0]:
                skip(4)
                if materials[material][1]: skip(4)
                if flags&4: skip(4)
            joints=read('4h');weights=read('4e')
            influenced.update(j for j,w in zip(joints,weights) if j>=0 and w>0)
        skip(indices*(2 if vertices>255 else 1))
    assert read('B')==1
    read('H')
    used,total=read('H'),read('H')
    names=[string() for _ in range(total)]
    skip(total*40)
    skip(total*2)
    keys={}
    for _ in range(read('H')):
        frame=read('H')
        keys[frame]=[read('10f') for _ in range(total)]
    assert offset==len(data),'Unexpected animation record layout'
    assert influenced==set(range(used)),'Animated bones have no skin weights'
    return names,keys

def differences(a,b):
    travel=max(sum((x-y)**2 for x,y in zip(p[:3],q[:3]))**.5 for p,q in zip(a,b))
    def angle(p,q):
        dot=abs(sum(x*y for x,y in zip(p[3:7],q[3:7])))
        return 2*math.acos(min(1,max(0,dot)))
    rotation=max(angle(p,q) for p,q in zip(a,b))
    return travel,rotation

for kart,filename in (('chaos_minidozer','dozer_tracks.spm'),('guard_scoutwalker','walker_gait.spm')):
    names,keys=animation(CODE/'data/karts'/kart/filename)
    assert {0,6,24}<=keys.keys()
    travel,turn=differences(keys[0],keys[6])
    seam,angle=differences(keys[0],keys[24])
    assert travel>.02 or turn>.1,(kart,'Mechanism does not move',travel,turn)
    assert seam<.005 and angle<.005,(kart,'Discontinuous loop',seam,angle)
    print(f'PASS exported motion: {kart}; {len(names)} weighted bones, {len(keys)} frames; travel {travel:.4f}, turn {turn:.3f}, loop seam {seam:.6f}')
