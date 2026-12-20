#!/usr/bin/env python3
"""Rig + animasi hero Sculta Arcadia.
Input work/hero-sculta-raw/hero-{cowok,cewek}-raw.glb (Sculta, sumbu resep
x kanan / y atas / z depan, tereksport sebagai glTF x, z_resep, -y_resep).
Output www/models/hero_{cowok,cewek}.glb: Y-up, skeleton hips/spine/chest/
head + lengan/tangan/handslot + kaki, skinning rigid per bagian bernama,
animasi Idle/Walking_A/Running_A/1H_Melee_Attack_Chop/Jump_Full_Short/
Death_A/Hit_A/Cheer.
"""
import json, struct, os, math, re
ROOT=os.path.expanduser('~/workspace/arcadia-rpg')

# nama joint -> (posisi global bind, parent)
JOINTS=[
 ('hips',(0,0.72,0),None),
 ('spine',(0,0.86,0),'hips'),
 ('chest',(0,1.00,0),'spine'),
 ('head',(0,1.18,0),'chest'),
 ('upperarm.l',(-0.24,1.04,0),'chest'),
 ('lowerarm.l',(-0.40,0.83,0.02),'upperarm.l'),
 ('hand.l',(-0.47,0.63,0.04),'lowerarm.l'),
 ('handslot.l',(-0.48,0.54,0.05),'hand.l'),
 ('upperarm.r',(0.24,1.04,0),'chest'),
 ('lowerarm.r',(0.40,0.83,0.02),'upperarm.r'),
 ('hand.r',(0.47,0.63,0.04),'lowerarm.r'),
 ('handslot.r',(0.48,0.54,0.05),'hand.r'),
 ('upperleg.l',(-0.14,0.66,0),'hips'),
 ('lowerleg.l',(-0.16,0.38,0.01),'upperleg.l'),
 ('foot.l',(-0.16,0.16,0),'lowerleg.l'),
 ('upperleg.r',(0.14,0.66,0),'hips'),
 ('lowerleg.r',(0.16,0.38,0.01),'upperleg.r'),
 ('foot.r',(0.16,0.16,0),'lowerleg.r'),
]
JIDX={n:i for i,(n,_,_) in enumerate(JOINTS)}
JPOS={n:p for n,p,_ in JOINTS}

def joint_for(part):
    side='r' if part.endswith('_r') else 'l' if part.endswith('_l') else None
    base=re.sub(r'_[lr]$','',part)
    if re.match(r'(kepala|dagu|mata|alis|pipi|telinga|hidung|mulut|rambut|poni|spike)',base): return 'head'
    if re.match(r'(torso|kerah|ritsleting|panel_rompi|tali_ransel|ransel|leher)',base): return 'chest'
    if re.match(r'(lengan_atas|ban_lengan|ban_trim)',base): return f'upperarm.{side}'
    if re.match(r'(lengan_bawah|manset_sarung)',base): return f'lowerarm.{side}'
    if re.match(r'(tangan|jempol|gesper_sarung)',base): return f'hand.{side}'
    if re.match(r'(celana_lipatan|betis|kaus|manset_sepatu)',base): return f'lowerleg.{side}'
    if re.match(r'(celana|saku|paha)',base): return f'upperleg.{side}'
    if re.match(r'(sepatu|sol|tali_sepatu|gesper_sepatu)',base): return f'foot.{side}'
    return 'hips'  # perut, sabuk, pouch, pinggul, rok, panel rok, dll

def quat(rx,ry,rz):
    # Euler XYZ (radian) -> quaternion xyzw
    cx,sx=math.cos(rx/2),math.sin(rx/2); cy,sy=math.cos(ry/2),math.sin(ry/2)
    cz,sz=math.cos(rz/2),math.sin(rz/2)
    return (sx*cy*cz+cx*sy*sz, cx*sy*cz-sx*cy*sz, cx*cy*sz+sx*sy*cz, cx*cy*cz-sx*sy*sz)

# klip: daftar key (t, {joint:(rx,ry,rz)}, offset hips)
def clip_idle():
    return [(0,{},(0,0,0)),
            (1.0,{'chest':(0.03,0,0),'head':(0,0.08,0.02),
                  'upperarm.l':(0.05,0,0.03),'upperarm.r':(-0.05,0,-0.03)},(0,0.012,0)),
            (2.0,{},(0,0,0))]
def clip_walk(run=False):
    A=0.85 if run else 0.55; arm=0.75 if run else 0.45; T=0.55 if run else 0.85
    lean=0.22 if run else 0.06
    def pose(s):
        return {'upperleg.l':(A*s,0,0),'upperleg.r':(-A*s,0,0),
                'lowerleg.l':(max(0,-0.9*s) if run else max(0,-0.55*s),0,0),
                'lowerleg.r':(max(0,0.9*s) if run else max(0,0.55*s),0,0),
                'foot.l':(0.3*s,0,0),'foot.r':(-0.3*s,0,0),
                'upperarm.l':(-arm*s,0,0.04),'upperarm.r':(arm*s,0,-0.04),
                'lowerarm.l':(-0.5 if run else -0.25,0,0),'lowerarm.r':(-0.5 if run else -0.25,0,0),
                'chest':(lean,0.10*s,0),'head':(-lean*0.6,0,0)}
    return [(0,pose(1),(0,0.02,0)),(T/4,pose(0),(0,-0.015,0)),
            (T/2,pose(-1),(0,0.02,0)),(3*T/4,pose(0),(0,-0.015,0)),(T,pose(1),(0,0.02,0))]
CLIPS={
 'Idle':clip_idle(),
 'Walking_A':clip_walk(False),
 'Running_A':clip_walk(True),
 '1H_Melee_Attack_Chop':[
   (0,{},(0,0,0)),
   (0.18,{'upperarm.r':(-0.4,0,2.35),'lowerarm.r':(-0.5,0,0),'chest':(0,-0.35,0),'head':(0,-0.2,0)},(0,0.02,0)),
   (0.34,{'upperarm.r':(-1.5,0,0.25),'lowerarm.r':(-0.1,0,0),'chest':(0.28,0.3,0),'head':(0.15,0.15,0)},(0,-0.03,0.05)),
   (0.62,{},(0,0,0))],
 'Jump_Full_Short':[
   (0,{},(0,0,0)),
   (0.16,{'upperleg.l':(0.5,0,0),'upperleg.r':(0.5,0,0),'lowerleg.l':(0.8,0,0),'lowerleg.r':(0.8,0,0),
          'upperarm.l':(0.6,0,0.4),'upperarm.r':(0.6,0,-0.4),'chest':(0.25,0,0)},(0,-0.09,0)),
   (0.42,{'upperleg.l':(-0.7,0,0),'upperleg.r':(-0.5,0,0),'lowerleg.l':(1.0,0,0),'lowerleg.r':(0.7,0,0),
          'upperarm.l':(0,0,2.4),'upperarm.r':(0,0,-2.4),'chest':(-0.08,0,0)},(0,0.38,0)),
   (0.72,{},(0,0,0))],
 'Death_A':[
   (0,{},(0,0,0)),
   (0.35,{'hips':(-0.5,0,0),'chest':(-0.3,0,0),'head':(-0.4,0,0),
          'upperarm.l':(0,0,1.2),'upperarm.r':(0,0,-1.2)},(0,-0.18,-0.08)),
   (0.9,{'hips':(-1.45,0,0),'chest':(-0.15,0,0),'head':(-0.3,0,0.2),
         'upperarm.l':(0,0,1.5),'upperarm.r':(0,0,-1.4),
         'upperleg.l':(0.15,0,0.1),'upperleg.r':(-0.1,0,-0.1)},(0,-0.52,-0.25))],
 'Hit_A':[
   (0,{},(0,0,0)),
   (0.12,{'chest':(-0.32,0.25,0),'head':(-0.3,0.3,0),
          'upperarm.l':(0.5,0,0.7),'upperarm.r':(0.5,0,-0.7)},(0,0,-0.05)),
   (0.4,{},(0,0,0))],
 'Cheer':[
   (0,{},(0,0,0)),
   (0.3,{'upperarm.l':(0,0,2.6),'upperarm.r':(0,0,-2.6),'head':(-0.15,0,0.08)},(0,0.09,0)),
   (0.55,{'upperarm.l':(0,0,2.3),'upperarm.r':(0,0,-2.3)},(0,0,0)),
   (0.85,{'upperarm.l':(0,0,2.6),'upperarm.r':(0,0,-2.6),'head':(-0.15,0,-0.08)},(0,0.09,0)),
   (1.15,{},(0,0,0))],
}

def load_glb(path):
    d=open(path,'rb').read(); assert d[:4]==b'glTF'
    ln=struct.unpack('<I',d[12:16])[0]
    g=json.loads(d[20:20+ln]); off=20+ln
    bln=struct.unpack('<I',d[off:off+4])[0]
    return g, bytearray(d[off+8:off+8+bln])

def save_glb(path,g,binbuf):
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*((4-len(js)%4)%4)
    bb=bytes(binbuf); bb+=b'\0'*((4-len(bb)%4)%4)
    total=12+8+len(js)+8+len(bb)
    with open(path,'wb') as f:
        f.write(struct.pack('<III',0x46546C67,2,total))
        f.write(struct.pack('<I',len(js))+b'JSON'+js)
        f.write(struct.pack('<I',len(bb))+b'BIN\0'+bb)

def rig(src,dst):
    g,binbuf=load_glb(src)
    # 1) putar geometri ke Y-up: (x,y,z)_baru = (x, -z, y)_raw
    done=set()
    for mesh in g['meshes']:
        for prim in mesh['primitives']:
            for attr in ('POSITION','NORMAL'):
                ai=prim['attributes'].get(attr)
                if ai is None or ai in done: continue
                done.add(ai); acc=g['accessors'][ai]; bv=g['bufferViews'][acc['bufferView']]
                start=bv.get('byteOffset',0)+acc.get('byteOffset',0)
                vals=list(struct.unpack_from(f"<{acc['count']*3}f",binbuf,start))
                out=[]
                for i in range(acc['count']):
                    x,y,z=vals[i*3:i*3+3]; out+= [x,-z,y]
                if attr=='NORMAL':
                    for i in range(acc['count']):
                        x,y,z=out[i*3:i*3+3]; l=math.sqrt(x*x+y*y+z*z) or 1
                        out[i*3:i*3+3]=[x/l,y/l,z/l]
                struct.pack_into(f"<{len(out)}f",binbuf,start,*out)
                if attr=='POSITION':
                    xs=out[0::3];ys=out[1::3];zs=out[2::3]
                    acc['min']=[min(xs),min(ys),min(zs)]; acc['max']=[max(xs),max(ys),max(zs)]
    for m in g.get('materials',[]): m['doubleSided']=True

    def append(data,ctype,atype,count,minmax=None):
        while len(binbuf)%4: binbuf.append(0)
        off=len(binbuf); binbuf.extend(data)
        g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(data)})
        acc={'bufferView':len(g['bufferViews'])-1,'componentType':ctype,
             'count':count,'type':atype}
        if minmax: acc['min'],acc['max']=minmax
        g['accessors'].append(acc); return len(g['accessors'])-1

    # 2) node joint
    base=len(g['nodes']); jnode={}
    for name,pos,parent in JOINTS:
        pp=JPOS[parent] if parent else (0,0,0)
        g['nodes'].append({'name':name,'translation':[pos[i]-pp[i] for i in range(3)],'children':[]})
        jnode[name]=base+JIDX[name]
    for name,pos,parent in JOINTS:
        if parent: g['nodes'][jnode[parent]]['children'].append(jnode[name])
    # 3) inverse bind matrices (translasi saja)
    ibm=b''.join(struct.pack('<16f',1,0,0,0, 0,1,0,0, 0,0,1,0,
                             -JPOS[n][0],-JPOS[n][1],-JPOS[n][2],1) for n,_,_ in JOINTS)
    ibm_acc=append(ibm,5126,'MAT4',len(JOINTS))
    g['skins']=[{'name':'arcadia_rig','joints':[jnode[n] for n,_,_ in JOINTS],
                 'skeleton':jnode['hips'],'inverseBindMatrices':ibm_acc}]
    # 4) skinning rigid per bagian
    for node in g['nodes'][:base]:
        if 'mesh' not in node: continue
        ji=JIDX[joint_for(node.get('name',''))]
        mesh=g['meshes'][node['mesh']]
        for prim in mesh['primitives']:
            cnt=g['accessors'][prim['attributes']['POSITION']]['count']
            prim['attributes']['JOINTS_0']=append(bytes([ji,0,0,0])*cnt,5121,'VEC4',cnt)
            prim['attributes']['WEIGHTS_0']=append(
                struct.pack(f"<{cnt*4}f",*([1.0,0,0,0]*cnt)),5126,'VEC4',cnt)
        node['skin']=0
    g['scenes']=[{'nodes':list(range(base))+[jnode['hips']]}]
    g['scene']=0
    # 5) animasi
    g['animations']=[]
    for cname,keys in CLIPS.items():
        times=[k[0] for k in keys]
        tacc=append(struct.pack(f"<{len(times)}f",*times),5126,'SCALAR',len(times),
                    ([min(times)],[max(times)]))
        samplers=[];channels=[]
        joints_used=sorted({j for _,pose,_ in keys for j in pose})
        for jn in joints_used:
            vals=[]
            for _,pose,_ in keys: vals+=quat(*pose.get(jn,(0,0,0)))
            vacc=append(struct.pack(f"<{len(vals)}f",*vals),5126,'VEC4',len(keys))
            samplers.append({'input':tacc,'output':vacc,'interpolation':'LINEAR'})
            channels.append({'sampler':len(samplers)-1,
                             'target':{'node':jnode[jn],'path':'rotation'}})
        # translasi hips
        hp=JPOS['hips']; vals=[]
        for _,_,off in keys: vals+=[hp[0]+off[0],hp[1]+off[1],hp[2]+off[2]]
        vacc=append(struct.pack(f"<{len(vals)}f",*vals),5126,'VEC3',len(keys))
        samplers.append({'input':tacc,'output':vacc,'interpolation':'LINEAR'})
        channels.append({'sampler':len(samplers)-1,
                         'target':{'node':jnode['hips'],'path':'translation'}})
        g['animations'].append({'name':cname,'samplers':samplers,'channels':channels})
    g['buffers']=[{'byteLength':len(binbuf)}]
    save_glb(dst,g,binbuf)
    print(dst, os.path.getsize(dst),'bytes, nodes',len(g['nodes']),
          'joints',len(JOINTS),'animasi',[a['name'] for a in g['animations']])

if __name__=='__main__':
    for name in ('cowok','cewek'):
        rig(os.path.join(ROOT,f'work/hero-sculta-raw/hero-{name}-raw.glb'),
            os.path.join(ROOT,f'www/models/hero_{name}.glb'))
