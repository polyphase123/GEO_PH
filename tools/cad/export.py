"""Packs the built meshes of the 3D Builds design into js/cad.js"""
import json,glob,base64,struct,os
import numpy as np
need='valve valve_cut motor motor_cut pump pump_cut turbine turbine_cut bearing bearing_cut generator generator_cut generator_rotor separator separator_cut trafo trafo_cut trafo_bush wellhead truck wheel'.split()
S={};A={};blob=b''
for n in need:
    d=json.load(open(f'cadout/{n}.json')); A[n]=[]
    for b in d['bodies']:
        k=b['file'].replace('.part','')
        A[n].append([k,b['color']])
        if k in S: continue
        s=d['shapes'][b['shape']]; p=np.frombuffer(base64.b64decode(s['positions']),'<f4').reshape(-1,3); i=np.frombuffer(base64.b64decode(s['indices']),'<u4')
        assert len(p)<65536
        # millimetres, Z up -> metres, Y up
        p=np.stack([p[:,0],p[:,2],-p[:,1]],1)/1000
        lo,hi=p.min(0),p.max(0); e=np.where(hi-lo>0,hi-lo,1)
        u=np.round((p-lo)/e*65535).astype('<u2'); 
        r=u.T.tobytes()
        S[k]=[len(blob),len(p),len(i)]+[round(float(x),4) for x in (*lo,*e)]
        blob+=r+i.astype('<u2').tobytes()
js='/* Machine shapes, modelled in 3D Builds (Claude). Written by tools/cad/export.py, not by hand. */\n(function (root) {\nroot.CADDATA = '+json.dumps({'S':S,'A':A},separators=(',',':'))+';\nroot.CADBIN = "'+base64.b64encode(blob).decode()+'";\n})(self);\n'
open('js/cad.js','w').write(js); import gzip
print(len(S),'shapes',len(js)//1024,'KB, gzip',len(gzip.compress(js.encode()))//1024,'tris',sum(v[2] for v in S.values())//3)
