#!/usr/bin/env python3
"""Render QC v38: smooth vertex-normal shading, warna linear->sRGB,
latar terang, supersampling; sheet pose + banding foto contoh vs model."""
import json,math,os,struct
from PIL import Image,ImageDraw,ImageFont
import numpy as np
ROOT=os.path.expanduser('~/workspace/arcadia-rpg')
REF_GIRL=os.path.expanduser('~/workspace/user/media_library/image/12/12089c7638537925ed1279c648cb83e15f8de236fc84c2dfa7c249442d936419.jpg')
REF_BOY=os.path.expanduser('~/workspace/user/media_library/image/57/57cc6116fc5bd81c9da7a15fc3fa3252077c3ec774cb15acfe5d8f59c3d7e994.jpg')

def load(path):
    d=open(path,'rb').read();ln=struct.unpack('<I',d[12:16])[0]
    g=json.loads(d[20:20+ln]);off=20+ln;bln=struct.unpack('<I',d[off:off+4])[0]
    return g,d[off+8:off+8+bln]
def acc(g,binb,ai):
    a=g['accessors'][ai];bv=g['bufferViews'][a['bufferView']]
    start=bv.get('byteOffset',0)+a.get('byteOffset',0)
    comp={5126:('f',4),5123:('H',2),5125:('I',4),5121:('B',1)}[a['componentType']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    vals=struct.unpack_from(f"<{a['count']*n}{comp[0]}",binb,start)
    return [vals[i*n:(i+1)*n] for i in range(a['count'])]
def mm(A,B):return [sum(A[r*4+k]*B[k*4+c] for k in range(4)) for r in range(4) for c in range(4)]
def mT(x,y,z):return [1,0,0,x,0,1,0,y,0,0,1,z,0,0,0,1]
def mR(q):
    x,y,z,w=q;return [1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),0,2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),0,2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),0,0,0,0,1]
def apply(M,p):return (M[0]*p[0]+M[1]*p[1]+M[2]*p[2]+M[3],M[4]*p[0]+M[5]*p[1]+M[6]*p[2]+M[7],M[8]*p[0]+M[9]*p[1]+M[10]*p[2]+M[11])
def apply_dir(M,p):
    v=(M[0]*p[0]+M[1]*p[1]+M[2]*p[2],M[4]*p[0]+M[5]*p[1]+M[6]*p[2],M[8]*p[0]+M[9]*p[1]+M[10]*p[2])
    l=math.sqrt(sum(x*x for x in v)) or 1;return tuple(x/l for x in v)
def slerp(q1,q2,t):
    dot=sum(a*b for a,b in zip(q1,q2))
    if dot<0:q2=tuple(-v for v in q2);dot=-dot
    if dot>.9995:
        r=tuple(a+(b-a)*t for a,b in zip(q1,q2));l=math.sqrt(sum(v*v for v in r));return tuple(v/l for v in r)
    th=math.acos(min(1,dot));s=math.sin(th)
    return tuple((math.sin((1-t)*th)*a+math.sin(t*th)*b)/s for a,b in zip(q1,q2))
def lin2srgb(c):return 12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055

class Hero:
    def __init__(self,path):
        self.g,self.binb=load(path);g=self.g
        self.parent={}
        for i,n in enumerate(g['nodes']):
            for c in n.get('children',[]):self.parent[c]=i
        skin=g['skins'][0];self.joints=skin['joints']
        self.ibm=[list(m) for m in acc(g,self.binb,skin['inverseBindMatrices'])]
        self.ibm=[[m[c*4+r] for r in range(4) for c in range(4)] for m in self.ibm]
        self.tris=[]
        for node in g['nodes']:
            if 'mesh' not in node:continue
            for prim in g['meshes'][node['mesh']]['primitives']:
                pos=acc(g,self.binb,prim['attributes']['POSITION'])
                nor=acc(g,self.binb,prim['attributes']['NORMAL'])
                jnt=acc(g,self.binb,prim['attributes']['JOINTS_0'])
                wgt=acc(g,self.binb,prim['attributes']['WEIGHTS_0'])
                idx=[v[0] for v in acc(g,self.binb,prim['indices'])]
                mat=g['materials'][prim['material']]
                col=tuple(lin2srgb(c) for c in mat['pbrMetallicRoughness']['baseColorFactor'][:3])
                for i in range(0,len(idx),3):
                    ii=[idx[i+k] for k in range(3)]
                    self.tris.append(([pos[j] for j in ii],[nor[j] for j in ii],[jnt[j] for j in ii],[wgt[j] for j in ii],col))
    def pose(self,name,t):
        g=self.g;local={i:(tuple(n.get('translation',[0,0,0])),(0,0,0,1)) for i,n in enumerate(g['nodes'])}
        anim=next((a for a in g['animations'] if a['name']==name),None)
        if anim:
            for ch in anim['channels']:
                s=anim['samplers'][ch['sampler']];times=[v[0] for v in acc(g,self.binb,s['input'])];vals=acc(g,self.binb,s['output'])
                if t<=times[0]:v=vals[0]
                elif t>=times[-1]:v=vals[-1]
                else:
                    k=next(i for i in range(len(times)-1) if times[i]<=t<=times[i+1]);f=(t-times[k])/(times[k+1]-times[k])
                    v=slerp(vals[k],vals[k+1],f) if ch['target']['path']=='rotation' else tuple(a+(b-a)*f for a,b in zip(vals[k],vals[k+1]))
                tr,rot=local[ch['target']['node']]
                local[ch['target']['node']]=(tr,tuple(v)) if ch['target']['path']=='rotation' else (tuple(v),rot)
        world={}
        def comp(i):
            if i not in world:
                tr,rot=local[i];m=mm(mT(*tr),mR(rot))
                if i in self.parent:m=mm(comp(self.parent[i]),m)
                world[i]=m
            return world[i]
        return [mm(comp(node),self.ibm[ji]) for ji,node in enumerate(self.joints)]
    def render(self,anim='Idle',t=0,yaw=0,W=420,H=640,bg=(247,244,250)):
        SS=2;W2,H2=W*SS,H*SS;skin=self.pose(anim,t)
        cy,sy=math.cos(yaw),math.sin(yaw);out=[]
        light=( -.35,.75,.85);ll=math.sqrt(sum(x*x for x in light));light=tuple(x/ll for x in light)
        for vs,ns,js,ws,col in self.tris:
            pts=[];shades=[]
            for v,n,j,w in zip(vs,ns,js,ws):
                p=[0,0,0];nn=[0,0,0]
                for jj,ww in zip(j,w):
                    if ww<=0:continue
                    pp=apply(skin[jj],v);nd=apply_dir(skin[jj],n)
                    for k in range(3):p[k]+=pp[k]*ww;nn[k]+=nd[k]*ww
                x,y,z=p;xr=x*cy+z*sy;zr=-x*sy+z*cy
                nx,ny,nz=nn;nxr=nx*cy+nz*sy;nzr=-nx*sy+nz*cy
                l=math.sqrt(nxr*nxr+ny*ny+nzr*nzr) or 1;nxr,ny,nzr=nxr/l,ny/l,nzr/l
                diff=max(0,nxr*light[0]+ny*light[1]+nzr*light[2])
                rim=max(0,1-abs(nzr))*.10
                shades.append(min(1.08,.74+.34*diff+rim))
                scale=H2/2.28
                pts.append((W2/2+xr*scale,H2*.965-y*scale,zr))
            depth=sum(p[2] for p in pts)/3
            # warna rata-rata shade vertex (smooth-ish pada segitiga kecil)
            sh=sum(shades)/3
            rgb=tuple(int(255*min(1,c*sh)) for c in col)
            out.append((depth,pts,rgb,shades))
        # rasterizer z-buffer dengan interpolasi shade per-vertex (smooth)
        canvas=np.ones((H2,W2,3),dtype=np.float32)*np.array(bg,dtype=np.float32)
        yy,xx=np.mgrid[0:H2,0:W2]
        shadow=((xx-W2/2)/(W2*.32))**2+((yy-H2*.953)/(H2*.028))**2<1
        canvas[shadow]=np.array((218,210,226),dtype=np.float32)
        zbuf=np.full((H2,W2),-1e9,dtype=np.float32)
        for depth,pts,rgb,shades in out:
            xs=np.array([q[0] for q in pts]);ys=np.array([q[1] for q in pts]);zs=np.array([q[2] for q in pts])
            x0,x1=max(0,int(xs.min())),min(W2-1,int(xs.max())+1)
            y0,y1=max(0,int(ys.min())),min(H2-1,int(ys.max())+1)
            if x1<x0 or y1<y0:continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
            den=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
            if abs(den)<1e-9:continue
            a=((ys[1]-ys[2])*(gx-xs[2])+(xs[2]-xs[1])*(gy-ys[2]))/den
            bb=((ys[2]-ys[0])*(gx-xs[2])+(xs[0]-xs[2])*(gy-ys[2]))/den
            cc=1-a-bb;mask=(a>=0)&(bb>=0)&(cc>=0)
            if not mask.any():continue
            z=a*zs[0]+bb*zs[1]+cc*zs[2]
            sub=zbuf[y0:y1+1,x0:x1+1];mask &= z>sub
            if not mask.any():continue
            sh=a*shades[0]+bb*shades[1]+cc*shades[2]
            col=np.array(rgb,dtype=np.float32)  # rgb sudah termasuk shade rata-rata; koreksi rasio
            base=np.array([c*255 for c in col_base],dtype=np.float32) if False else None
            pix=np.clip(np.array(rgb,dtype=np.float32)[None,None,:]*(sh[:,:,None]/max(.01,sum(shades)/3)),0,255)
            region=canvas[y0:y1+1,x0:x1+1];region[mask]=pix[mask]
            sub[mask]=z[mask]
        img=Image.fromarray(canvas.astype(np.uint8))
        return img.resize((W,H),Image.LANCZOS)

def font(sz=30):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p):return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
def fit_ref(path,W,H):
    im=Image.open(path).convert('RGB');im.thumbnail((W,H),Image.LANCZOS)
    canvas=Image.new('RGB',(W,H),(255,255,255));canvas.paste(im,((W-im.width)//2,(H-im.height)//2));return canvas

if __name__=='__main__' and os.environ.get('ONLY')=='beforeafter':
    W,H=380,620;sheet=Image.new('RGB',(W*6,H+58),(255,255,255));dr=ImageDraw.Draw(sheet)
    cols=[('CONTOH CEWEK',fit_ref(REF_GIRL,W,H)),
          ('CEWEK v37 KOTAK',Hero(os.path.join(ROOT,'work/hero-v37-backup/hero_cewek.glb')).render('Idle',0,0,W,H)),
          ('CEWEK v38 SMOOTH',Hero(os.path.join(ROOT,'www/models/hero_cewek.glb')).render('Idle',0,0,W,H)),
          ('CONTOH COWOK',fit_ref(REF_BOY,W,H)),
          ('COWOK v37 KOTAK',Hero(os.path.join(ROOT,'work/hero-v37-backup/hero_cowok.glb')).render('Idle',0,0,W,H)),
          ('COWOK v38 SMOOTH',Hero(os.path.join(ROOT,'www/models/hero_cowok.glb')).render('Idle',0,0,W,H))]
    for i,(label,im) in enumerate(cols):
        sheet.paste(im,(i*W,58));dr.text((i*W+W//2,28),label,fill=(45,35,60),font=font(24),anchor='mm')
    out=os.path.join(ROOT,'docs/hero-v38-sebelum-sesudah.png');sheet.save(out);print(out,sheet.size);raise SystemExit
if __name__=='__main__':
    heroes={n:Hero(os.path.join(ROOT,f'www/models/hero_{n}.glb')) for n in ('cowok','cewek')}
    # banding contoh vs model depan + 3/4
    W,H=430,700;sheet=Image.new('RGB',(W*4,H+58),(255,255,255));dr=ImageDraw.Draw(sheet)
    cols=[('CONTOH CEWEK',fit_ref(REF_GIRL,W,H)),('MODEL CEWEK v38',heroes['cewek'].render('Idle',0,0,W,H)),
          ('CONTOH COWOK',fit_ref(REF_BOY,W,H)),('MODEL COWOK v38',heroes['cowok'].render('Idle',0,0,W,H))]
    for i,(label,im) in enumerate(cols):
        sheet.paste(im,(i*W,58));dr.text((i*W+W//2,28),label,fill=(45,35,60),font=font(27),anchor='mm')
    out=os.path.join(ROOT,'docs/hero-v38-banding-contoh.png');sheet.save(out);print(out,sheet.size)
    if os.environ.get('ONLY')=='compare':raise SystemExit
    # sheet pose
    poses=[('Idle',0),('Walking_A',0),('Running_A',0),('1H_Melee_Attack_Chop',.34),('Jump_Full_Short',.42),('Cheer',.3)]
    W,H=340,520;sheet=Image.new('RGB',(W*len(poses),H*2+50),(247,244,250));dr=ImageDraw.Draw(sheet)
    for c,(anim,t) in enumerate(poses):dr.text((c*W+W//2,25),anim,fill=(45,35,60),font=font(22),anchor='mm')
    for r,name in enumerate(('cowok','cewek')):
        for c,(anim,t) in enumerate(poses):sheet.paste(heroes[name].render(anim,t,.32,W,H),(c*W,50+r*H))
    out=os.path.join(ROOT,'docs/hero-sculta-qc-v38.png');sheet.save(out);print(out,sheet.size)
    if os.environ.get('ONLY')=='poses':raise SystemExit
    # turntable frames
    fdir=os.path.join(ROOT,'work/hero-turntable-v38');os.makedirs(fdir,exist_ok=True)
    for i in range(72):
        yaw=i/72*2*math.pi;frame=Image.new('RGB',(840,700),(247,244,250))
        frame.paste(heroes['cewek'].render('Idle',i/24,yaw,420,700),(0,0))
        frame.paste(heroes['cowok'].render('Idle',i/24,yaw,420,700),(420,0))
        frame.save(os.path.join(fdir,f'f{i:03d}.png'))
    print('frames',fdir)
