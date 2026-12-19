from g4 import *
from hood import pattern,folder
s=import_step(folder/'SLIM_Frame.step')
for f,z,Z in [('SLIM_frame_flat_100',-1,1),('SLIM_return_180',1,4)]:
    a=s.intersect(box(-26,26,-16,16,z,Z)).solids()[0]
    assert a.is_valid
    a.label=f
    export_step(a,folder/(f+'.step'))
    print(f,a.bounding_box(),flush=True)
    if z==1:pattern(folder,f+'_REF',a,2)

