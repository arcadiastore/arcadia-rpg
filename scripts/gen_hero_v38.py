#!/usr/bin/env python3
"""Hero Arcadia v38 SMOOTH: mesh prosedural halus mendekati foto contoh Yahana.

Catatan: eval Sculta dari clone lokal tidak dijalankan pada putaran ini karena
hasil baca repo memicu peringatan keamanan eksekusi sistem. Mesh dibangun
langsung sebagai glTF skinned agar rig/animasi v36 dipertahankan; resep
Sculta lama tetap menjadi referensi bagian/warna, bukan klaim eval baru.
Sumbu: Y atas, +Z depan, tinggi karakter sekitar 1,9 satuan game.
"""
import json, math, os, struct, importlib.util
ROOT=os.path.expanduser('~/workspace/arcadia-rpg')
spec=importlib.util.spec_from_file_location('rig',os.path.join(ROOT,'scripts/rig_sculta_heroes.py'))
rigmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(rigmod)
JOINTS=rigmod.JOINTS;JIDX=rigmod.JIDX;JPOS=rigmod.JPOS;CLIPS=rigmod.CLIPS;quat=rigmod.quat

def srgb(hexs):
    vals=[int(hexs[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4 for v in vals)
MATS={
 'skin':('#ffe1c8',0,.58),'skin_shadow':('#f2b992',0,.62),
 'purple':('#7773d8',0,.42),'purple_dark':('#55519f',0,.48),'purple_light':('#8d89e8',0,.4),
 'cream':('#f4ecd9',0,.78),'cream_dark':('#ded0b2',0,.82),'white':('#fffdf7',0,.5),
 'brown':('#a96f3d',0,.72),'brown_dark':('#6d452a',0,.78),'tan':('#c68a4e',0,.7),
 'red':('#c92d2d',0,.55),'dark':('#2b252b',0,.5),'steel':('#718096',.65,.35),
 'green':('#315f50',0,.62),'green_dark':('#23483d',0,.66),
 'hair_girl':('#553327',0,.48),'hair_girl_light':('#6b4433',0,.45),
 'hair_boy':('#e62b25',0,.42),'hair_boy_light':('#ff5540',0,.4),'hair_boy_dark':('#b91d22',0,.46),
 'eye_girl':('#7d2029',0,.22),'eye_boy':('#5b2d18',0,.22),'black':('#171114',0,.3),
 'blush':('#f7bda6',0,.75),'lip':('#b96a62',0,.55),'navy':('#46536b',.1,.55),
}
class Part:
    def __init__(self,name,mat,joint):
        self.name=name;self.mat=mat;self.joint=joint;self.v=[];self.idx=[];self.w=[]
    def add_v(self,p,weight=None):
        p=(p[0]*.84,p[1],p[2]*.88)
        self.v.append(p)
        if weight is None: weight={self.joint:1.0}
        items=sorted(weight.items(),key=lambda x:-x[1])[:4]
        s=sum(x[1] for x in items) or 1
        js=[JIDX[k] for k,_ in items]+[0]*(4-len(items))
        ws=[x[1]/s for x in items]+[0]*(4-len(items))
        self.w.append((js,ws));return len(self.v)-1
    def tri(self,a,b,c):self.idx += [a,b,c]
    def quad(self,a,b,c,d):self.tri(a,b,c);self.tri(a,c,d)

class Builder:
    def __init__(self):self.parts=[]
    def part(self,name,mat,joint):
        p=Part(name,mat,joint);self.parts.append(p);return p

def vadd(a,b):return tuple(x+y for x,y in zip(a,b))
def vsub(a,b):return tuple(x-y for x,y in zip(a,b))
def vmul(a,s):return tuple(x*s for x in a)
def vdot(a,b):return sum(x*y for x,y in zip(a,b))
def vcross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def vnorm(a):
    l=math.sqrt(vdot(a,a)) or 1;return vmul(a,1/l)
def vlerp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def bez(p0,p1,p2,p3,t):
    u=1-t;return tuple(u**3*p0[i]+3*u*u*t*p1[i]+3*u*t*t*p2[i]+t**3*p3[i] for i in range(3))
def catmull(points,t):
    # points includes endpoints; uniform Catmull-Rom over segments
    n=len(points)-1;f=min(.999999,max(0,t))*n;i=int(f);u=f-i
    p0=points[max(0,i-1)];p1=points[i];p2=points[i+1];p3=points[min(n,i+2)]
    return tuple(.5*((2*p1[k])+(-p0[k]+p2[k])*u+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*u*u+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*u**3) for k in range(3))

def ellipsoid(b,name,mat,joint,c,r,seg=36,rings=24,deform=None,weightfn=None):
    seg=max(14,int(seg*.38));rings=max(10,int(rings*.38))
    p=b.part(name,mat,joint);grid=[]
    for iy in range(rings+1):
        phi=math.pi*iy/rings;row=[]
        for ix in range(seg):
            th=2*math.pi*ix/seg
            q=(c[0]+r[0]*math.sin(phi)*math.cos(th),c[1]+r[1]*math.cos(phi),c[2]+r[2]*math.sin(phi)*math.sin(th))
            if deform:q=deform(q,ix/seg,iy/rings)
            row.append(p.add_v(q,weightfn(q,ix/seg,iy/rings) if weightfn else None))
        grid.append(row)
    for iy in range(rings):
        for ix in range(seg):
            a=grid[iy][ix];bb=grid[iy][(ix+1)%seg];cc=grid[iy+1][(ix+1)%seg];d=grid[iy+1][ix]
            p.quad(a,bb,cc,d)
    return p

def superellipsoid(b,name,mat,joint,c,r,exp=.58,seg=36,rings=24,rot=(0,0,0),weightfn=None):
    exp=.80+.20*exp  # v38: hilangkan kesan kotak, tetap sedikit berisi
    seg=max(14,int(seg*.38));rings=max(10,int(rings*.38))
    # exp<1 -> rounded box; rot Euler degrees XYZ approx applied Z then X then Y
    def tr(q):
        x,y,z=q
        for ang,axis in ((rot[2],'z'),(rot[0],'x'),(rot[1],'y')):
            a=math.radians(ang);co,si=math.cos(a),math.sin(a)
            if axis=='z':x,y=x*co-y*si,x*si+y*co
            elif axis=='x':y,z=y*co-z*si,y*si+z*co
            else:x,z=x*co+z*si,-x*si+z*co
        return (c[0]+x,c[1]+y,c[2]+z)
    p=b.part(name,mat,joint);grid=[]
    for iy in range(rings+1):
        phi=math.pi*iy/rings;row=[]
        for ix in range(seg):
            th=2*math.pi*ix/seg
            raw=(math.sin(phi)*math.cos(th),math.cos(phi),math.sin(phi)*math.sin(th))
            q=tuple(math.copysign(abs(v)**exp,v)*r[i] for i,v in enumerate(raw));q=tr(q)
            row.append(p.add_v(q,weightfn(q,ix/seg,iy/rings) if weightfn else None))
        grid.append(row)
    for iy in range(rings):
        for ix in range(seg):p.quad(grid[iy][ix],grid[iy][(ix+1)%seg],grid[iy+1][(ix+1)%seg],grid[iy+1][ix])
    return p

def tube(b,name,mat,joint,points,radii,seg=24,samples=28,cap=True,weightfn=None,flat_axis=None):
    """radii: list (t,rx,rz) or scalar. Elliptical swept tube."""
    seg=max(10,int(seg*.40));samples=max(8,int(samples*.48))
    p=b.part(name,mat,joint);rings=[]
    if isinstance(radii,(int,float)):radii=[(0,radii,radii),(1,radii,radii)]
    def rad(t):
        for i in range(len(radii)-1):
            if radii[i][0]<=t<=radii[i+1][0]:
                f=(t-radii[i][0])/max(1e-9,radii[i+1][0]-radii[i][0])
                return tuple(radii[i][k]+(radii[i+1][k]-radii[i][k])*f for k in (1,2))
        return radii[-1][1:]
    prev_n=None
    for si in range(samples+1):
        t=si/samples;c=catmull(points,t);c2=catmull(points,min(1,t+.01));tan=vnorm(vsub(c2,c)) if t<1 else vnorm(vsub(c,catmull(points,t-.01)))
        ref=(0,0,1) if abs(tan[2])<.85 else (0,1,0)
        n=vnorm(vcross(ref,tan));bn=vnorm(vcross(tan,n))
        if prev_n and vdot(n,prev_n)<0:n=vmul(n,-1);bn=vmul(bn,-1)
        prev_n=n;rx,rz=rad(t);row=[]
        for ix in range(seg):
            a=2*math.pi*ix/seg
            off=vadd(vmul(n,math.cos(a)*rx),vmul(bn,math.sin(a)*rz))
            if flat_axis=='z':off=(off[0],off[1],off[2]*.55)
            q=vadd(c,off);row.append(p.add_v(q,weightfn(q,t,ix/seg) if weightfn else None))
        rings.append(row)
    for si in range(samples):
        for ix in range(seg):p.quad(rings[si][ix],rings[si+1][ix],rings[si+1][(ix+1)%seg],rings[si][(ix+1)%seg])
    if cap:
        for end,flip in ((0,True),(samples,False)):
            c=catmull(points,end/samples);ci=p.add_v(c,weightfn(c,end/samples,0) if weightfn else None)
            for ix in range(seg):
                a=rings[end][ix];bb=rings[end][(ix+1)%seg]
                p.tri(ci,bb,a) if flip else p.tri(ci,a,bb)
    return p


def densify_sections(sections,sub=2):
    """Interpolasi Catmull-Rom antar-section loft -> siluet tidak patah-patah."""
    if len(sections)<3:return sections
    out=[]
    for i in range(len(sections)-1):
        p0=sections[max(0,i-1)];p1=sections[i];p2=sections[i+1];p3=sections[min(len(sections)-1,i+2)]
        for k in range(sub):
            t=k/sub
            out.append(tuple(.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t**3) for j in range(len(p1))))
    out.append(sections[-1]);return out

def loft_y(b,name,mat,joint,sections,seg=40,cap=True,weightfn=None,pleats=0):
    """sections bottom->top: (y,cx,cz,rx,rz)."""
    sections=densify_sections(sections)
    seg=max(18,int(seg*.40))
    p=b.part(name,mat,joint);rings=[]
    for si,(y,cx,cz,rx,rz) in enumerate(sections):
        row=[]
        for ix in range(seg):
            a=2*math.pi*ix/seg;mod=1+(pleats*math.cos(a*10) if pleats else 0)
            q=(cx+rx*mod*math.cos(a),y,cz+rz*mod*math.sin(a))
            row.append(p.add_v(q,weightfn(q,si/(len(sections)-1),ix/seg) if weightfn else None))
        rings.append(row)
    for si in range(len(sections)-1):
        for ix in range(seg):p.quad(rings[si][ix],rings[si][(ix+1)%seg],rings[si+1][(ix+1)%seg],rings[si+1][ix])
    if cap:
        for end,flip in ((0,False),(len(sections)-1,True)):
            y,cx,cz,rx,rz=sections[end];ci=p.add_v((cx,y,cz),weightfn((cx,y,cz),end/(len(sections)-1),0) if weightfn else None)
            for ix in range(seg):
                a=rings[end][ix];bb=rings[end][(ix+1)%seg]
                p.tri(ci,bb,a) if flip else p.tri(ci,a,bb)
    return p

def loft_z(b,name,mat,joint,sections,seg=36,weightfn=None):
    """sections back->front: (z,cx,cy,rx,ry)."""
    sections=densify_sections(sections)
    seg=max(18,int(seg*.40))
    p=b.part(name,mat,joint);rings=[]
    for si,(z,cx,cy,rx,ry) in enumerate(sections):
        row=[]
        for ix in range(seg):
            a=2*math.pi*ix/seg;q=(cx+rx*math.cos(a),cy+ry*math.sin(a),z)
            row.append(p.add_v(q,weightfn(q,si/(len(sections)-1),ix/seg) if weightfn else None))
        rings.append(row)
    for si in range(len(sections)-1):
        for ix in range(seg):p.quad(rings[si][ix],rings[si][(ix+1)%seg],rings[si+1][(ix+1)%seg],rings[si+1][ix])
    for end,flip in ((0,True),(len(sections)-1,False)):
        z,cx,cy,rx,ry=sections[end];ci=p.add_v((cx,cy,z),weightfn((cx,cy,z),end/(len(sections)-1),0) if weightfn else None)
        for ix in range(seg):
            a=rings[end][ix];bb=rings[end][(ix+1)%seg]
            p.tri(ci,a,bb) if flip else p.tri(ci,bb,a)
    return p

def panel(b,name,mat,joint,rows,thick=.018,weightfn=None):
    """Thick curved panel; rows are lists of xyz left->right, bottom->top."""
    # v38: densify 3x + dome halus agar panel tidak datar/kotak
    def dens(rows,sub=2):
        out=[]
        for r in range(len(rows)-1):
            for k in range(sub):
                t=k/sub;row=[]
                for c in range(len(rows[0])-1):
                    for j in range(sub):
                        u=j/sub
                        q=tuple((rows[r][c][m]*(1-t)*(1-u)+rows[r][c+1][m]*(1-t)*u+rows[r+1][c][m]*t*(1-u)+rows[r+1][c+1][m]*t*u) for m in range(3))
                        row.append(q)
                    if c==len(rows[0])-2:
                        row.append(tuple(rows[r][-1][m]*(1-t)+rows[r+1][-1][m]*t for m in range(3)))
                out.append(row)
        last=[]
        for c in range(len(rows[0])-1):
            for j in range(sub):
                u=j/sub;last.append(tuple(rows[-1][c][m]*(1-u)+rows[-1][c+1][m]*u for m in range(3)))
        last.append(rows[-1][-1]);out.append(last);return out
    rows=dens(rows)
    R0,C0=len(rows),len(rows[0])
    rows=[[ (q[0],q[1],q[2]+.022*math.sin(math.pi*ci/(C0-1))*math.sin(math.pi*ri/(R0-1))) for ci,q in enumerate(row)] for ri,row in enumerate(rows)]
    p=b.part(name,mat,joint);front=[];back=[]
    for ri,row in enumerate(rows):
        fr=[];bk=[]
        for ci,q in enumerate(row):
            fr.append(p.add_v(q,weightfn(q,ri,ci) if weightfn else None))
            bk.append(p.add_v((q[0],q[1],q[2]-thick),weightfn(q,ri,ci) if weightfn else None))
        front.append(fr);back.append(bk)
    R=len(rows);C=len(rows[0])
    for r in range(R-1):
        for c in range(C-1):
            p.quad(front[r][c],front[r][c+1],front[r+1][c+1],front[r+1][c])
            p.quad(back[r][c],back[r+1][c],back[r+1][c+1],back[r][c+1])
    for c in range(C-1):
        p.quad(front[0][c],back[0][c],back[0][c+1],front[0][c+1])
        p.quad(front[-1][c],front[-1][c+1],back[-1][c+1],back[-1][c])
    for r in range(R-1):
        p.quad(front[r][0],front[r+1][0],back[r+1][0],back[r][0])
        p.quad(front[r][-1],back[r][-1],back[r+1][-1],front[r+1][-1])
    return p

def face_patch(b,name,mat,center,rx,ry,depth=.012,seg=36):
    """Almond/disc patch hugging face front (+Z), center xyz."""
    p=b.part(name,mat,'head');rings=[]
    for ri in range(8):
        f=ri/7;row=[]
        for ix in range(seg):
            a=2*math.pi*ix/seg
            x=center[0]+rx*f*math.cos(a);y=center[1]+ry*f*math.sin(a)
            # curve back at edges following head ellipsoid roughly
            z=center[2]+depth*(1-f*f)-.10*((x-center[0])**2+(y-center[1])**2)
            row.append(p.add_v((x,y,z)))
        rings.append(row)
    ci=p.add_v((center[0],center[1],center[2]+depth+.002))
    for ix in range(seg):p.tri(ci,rings[1][ix],rings[1][(ix+1)%seg])
    for ri in range(1,7):
        for ix in range(seg):p.quad(rings[ri][ix],rings[ri+1][ix],rings[ri+1][(ix+1)%seg],rings[ri][(ix+1)%seg])
    return p

def arc_tube(b,name,mat,joint,center,rx,ry,z,a0,a1,r=.012):
    pts=[]
    for i in range(9):
        a=a0+(a1-a0)*i/8;pts.append((center[0]+rx*math.cos(a),center[1]+ry*math.sin(a),z+.006*math.sin(a)))
    return tube(b,name,mat,joint,pts,[(0,r*.55,r*.55),(.18,r,r),(.82,r,r),(1,r*.55,r*.55)],seg=14,samples=24)

def blend(j1,j2,t):return {j1:1-t,j2:t}
def smoothstep(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)

# ---------- shared body ----------
def head_and_face(b,girl=True):
    # Kepala lebar, pipi penuh, dagu kecil: ellipsoid dideformasi.
    def deform(q,u,v):
        x,y,z=q;ny=(y-1.465)/.305
        # sempitkan rahang/dagu, lebarkan pipi
        jaw=1-.34*smoothstep(-.15,-1.0,ny) if ny<-.15 else 1
        cheek=1+.05*math.exp(-((ny+.25)/.38)**2)
        x*=jaw*cheek
        if ny<-.72:y+=.025*smoothstep(-.72,-1,ny)  # dagu tidak lancip panjang
        # wajah depan sedikit rata agar mata anime menempel natural
        if z>.18:z=.18+(z-.18)*.82
        return (x,y,z)
    ellipsoid(b,'kepala','skin','head',(0,1.465,0),(.288,.308,.288),48,36,deform)
    tube(b,'leher','skin','chest',[(0,1.22,0),(0,1.13,0),(0,1.04,0)],[(0,.082,.078),(1,.088,.082)],28,10,
         weightfn=lambda q,t,u:blend('head','chest',smoothstep(.15,.85,t)))
    eye='eye_girl' if girl else 'eye_boy'
    for sd,sgn in (('r',1),('l',-1)):
        x=.112*sgn
        # telinga kecil membulat (cowok lebih terlihat)
        ellipsoid(b,f'telinga_{sd}','skin','head',(.282*sgn,1.44,-.01),(.040,.068,.050),24,18)
        # mata: putih almond tipis, iris mengisi hampir penuh, pupil, kilau
        face_patch(b,f'mata_putih_{sd}','white',(x,1.455,.268),.057,.077,.009)
        face_patch(b,f'mata_iris_{sd}',eye,(x,1.450,.276),.043,.065,.011)
        face_patch(b,f'mata_pupil_{sd}','black',(x,1.455,.284),.023,.045,.007)
        face_patch(b,f'mata_kilau_{sd}','white',(x-.016*sgn,1.498,.291),.014,.019,.005,24)
        face_patch(b,f'mata_kilau2_{sd}','white',(x+.018*sgn,1.418,.290),.008,.011,.004,20)
        # garis mata atas tebal melengkung + ekor halus; bawah sangat tipis
        arc_tube(b,f'garis_mata_{sd}','black','head',(x,1.455),.059,.079,.282,math.radians(8),math.radians(172),.0145)
        arc_tube(b,f'garis_mata_bawah_{sd}','brown_dark','head',(x,1.455),.059,.077,.277,math.radians(205),math.radians(335),.0045)
        # alis tipis, sebagian tertutup poni
        tube(b,f'alis_{sd}','hair_girl' if girl else 'brown_dark','head',
             [(x-.064*sgn,1.585,.250),(x-.018*sgn,1.606,.268),(x+.050*sgn,1.592,.256)],
             [(0,.004,.004),(.5,.008,.006),(1,.004,.004)],12,18)
        # blush sangat samar, rata (bukan bola pink v36)
        face_patch(b,f'pipi_{sd}','blush',(.180*sgn,1.355,.225),.045,.020,.003,28)
    ellipsoid(b,'hidung','skin_shadow','head',(0,1.378,.278),(.014,.017,.012),18,14)
    # mulut kecil lembut
    tube(b,'mulut','lip','head',[(-.029,1.302,.270),(-.009,1.295,.277),(.013,1.295,.277),(.031,1.303,.270)],
         [(0,.0035,.0035),(.5,.006,.004),(1,.0035,.0035)],12,20)

def arm(b,sd,sgn,glove=False):
    upper=f'upperarm.{sd}';lower=f'lowerarm.{sd}';hand=f'hand.{sd}'
    ellipsoid(b,f'bahu_{sd}','skin',upper,(.215*sgn,1.045,0),(.082,.085,.078),28,22)
    ellipsoid(b,f'siku_{sd}','skin',lower,(.372*sgn,.835,.025),(.060,.062,.058),24,18)
    tube(b,f'lengan_atas_{sd}','skin',upper,
         [(.20*sgn,1.065,0),(.270*sgn,.995,.005),(.335*sgn,.905,.018),(.372*sgn,.835,.025)],
         [(0,.076,.073),(.55,.067,.064),(1,.058,.055)],28,26,
         weightfn=lambda q,t,u:blend(upper,lower,smoothstep(.78,1,t)) if t>.78 else {upper:1})
    tube(b,f'lengan_bawah_{sd}','skin',lower,
         [(.372*sgn,.835,.025),(.408*sgn,.745,.035),(.432*sgn,.660,.045)],
         [(0,.057,.054),(1,.047,.045)],28,22,
         weightfn=lambda q,t,u:blend(lower,hand,smoothstep(.82,1,t)) if t>.82 else {lower:1})
    # ban lengan miring seperti contoh: ungu lebar, trim merah di tepi bawah
    tube(b,f'ban_lengan_{sd}','purple',upper,
         [(.282*sgn,.978,.008),(.326*sgn,.918,.016),(.360*sgn,.862,.022)],
         [(0,.082,.079),(1,.077,.074)],30,18)
    tube(b,f'ban_trim_{sd}','red',upper,
         [(.353*sgn,.870,.021),(.370*sgn,.838,.025)],
         [(0,.079,.076),(1,.075,.072)],30,8)
    tube(b,f'ban_garis_{sd}','purple_dark',upper,
         [(.296*sgn,.962,.010),(.338*sgn,.902,.018)],
         [(0,.084,.081),(1,.080,.077)],30,8)
    if glove:
        # manset besar + telapak lebar + jari-jari membulat terpisah
        loft_y(b,f'manset_sarung_{sd}','tan',lower,
               [(.625,.435*sgn,.048,.086,.081),(.670,.432*sgn,.045,.093,.088),(.715,.428*sgn,.042,.088,.083)],32,
               weightfn=lambda q,t,u:blend(lower,hand,smoothstep(.1,.75,t)))
        superellipsoid(b,f'gesper_sarung_{sd}','brown_dark',lower,(.440*sgn,.672,.132),(.030,.045,.014),.45,24,18,rot=(0,-8*sgn,5*sgn))
        ellipsoid(b,f'tangan_{sd}','brown',hand,(.440*sgn,.515,.055),(.082,.130,.052),36,28)
        # empat jari panjang membulat, sedikit menyebar
        for i,dx in enumerate((-.058,-.020,.018,.054)):
            ln=.175-.016*abs(i-1.5)
            tube(b,f'jari_{sd}_{i}','brown',hand,
                 [((.440+dx)*sgn,.455,.060),((.444+dx*1.25)*sgn,.385,.064),((.448+dx*1.45)*sgn,.455-ln,.062)],
                 [(0,.027,.024),(.75,.024,.021),(1,.010,.009)],20,20)
        tube(b,f'jempol_{sd}','brown',hand,
             [(.390*sgn,.535,.085),(.372*sgn,.470,.095),(.378*sgn,.405,.092)],
             [(0,.034,.030),(.7,.030,.026),(1,.014,.012)],20,20)
    else:
        ellipsoid(b,f'tangan_{sd}','skin',hand,(.440*sgn,.570,.050),(.052,.085,.034),32,24)
        for i,dx in enumerate((-.036,-.012,.012,.034)):
            ln=.145-.014*abs(i-1.5)
            tube(b,f'jari_{sd}_{i}','skin',hand,
                 [((.440+dx)*sgn,.525,.055),((.442+dx*1.2)*sgn,.465,.058),((.444+dx*1.35)*sgn,.525-ln,.056)],
                 [(0,.0145,.0125),(.75,.0125,.011),(1,.006,.005)],16,18)
        tube(b,f'jempol_{sd}','skin',hand,
             [(.407*sgn,.585,.072),(.392*sgn,.535,.080),(.395*sgn,.490,.078)],
             [(0,.017,.014),(1,.007,.006)],16,16)

def shoe(b,sd,sgn,girl=True):
    foot=f'foot.{sd}';x=.165*sgn
    # badan sepatu loft depan-belakang: ujung sangat membulat & besar
    loft_z(b,f'sepatu_{sd}','tan' if girl else 'brown',foot,[
        (-.145,x,.125,.102,.105),(-.07,x,.135,.124,.124),(.035,x,.122,.134,.124),
        (.145,x,.105,.132,.108),(.225,x,.088,.114,.086),(.275,x,.070,.080,.058),(.292,x,.056,.034,.032)],40)
    loft_z(b,f'sol_{sd}','brown_dark',foot,[
        (-.155,x,.026,.112,.026),(-.05,x,.024,.140,.026),(.12,x,.024,.146,.026),(.24,x,.025,.124,.025),(.295,x,.026,.070,.022)],36)
    superellipsoid(b,f'sepatu_ujung_{sd}','tan' if girl else 'brown',foot,(x,.112,.200),(.106,.112,.082),.46,32,24)
    if girl:
        # kaus/legging cokelat tinggi + dua strap biru-abu
        loft_y(b,f'kaus_{sd}','brown',f'lowerleg.{sd}',
               [(.16,x,-.015,.082,.080),(.27,x,-.012,.080,.078),(.375,x,-.008,.078,.076)],32)
        loft_y(b,f'kaus_atas_{sd}','brown_dark',f'lowerleg.{sd}',
               [(.345,x,-.008,.083,.081),(.39,x,-.008,.082,.080)],32)
        for i,(y,z,tilt) in enumerate(((.205,.105,-18),(.145,.175,-24))):
            superellipsoid(b,f'tali_sepatu_{sd}_{i}','navy',foot,(x,y,z),(.112,.014,.032),.5,28,16,rot=(tilt,0,0))
        superellipsoid(b,f'gesper_sepatu_{sd}','steel',foot,(x+.055*sgn,.178,.145),(.035,.040,.018),.45,20,14,rot=(-15,-10*sgn,0))
    else:
        # manset sepatu lebar terbalik khas cowok + strap gelap
        loft_y(b,f'manset_sepatu_{sd}','tan',f'lowerleg.{sd}',
               [(.235,x,-.012,.118,.112),(.285,x,-.012,.132,.126),(.355,x,-.012,.138,.132),(.385,x,-.012,.128,.122)],36)
        loft_y(b,f'kaus_{sd}','brown_dark',f'lowerleg.{sd}',
               [(.16,x,-.012,.088,.085),(.25,x,-.012,.090,.087)],32)
        for i,(y,z) in enumerate(((.205,.105),(.135,.185))):
            superellipsoid(b,f'tali_sepatu_{sd}_{i}','brown_dark',foot,(x,y,z),(.114,.015,.033),.5,28,16,rot=(-20,0,0))

def leg(b,sd,sgn,girl=True):
    upper=f'upperleg.{sd}';lower=f'lowerleg.{sd}'
    tube(b,f'paha_{sd}','skin',upper,
         [(.135*sgn,.68,0),(.150*sgn,.55,.008),(.160*sgn,.43,.010)],
         [(0,.088,.084),(1,.070,.067)],28,20,
         weightfn=lambda q,t,u:blend(upper,lower,smoothstep(.8,1,t)) if t>.8 else {upper:1})
    tube(b,f'betis_{sd}','skin',lower,
         [(.160*sgn,.43,.010),(.163*sgn,.32,.002),(.165*sgn,.20,-.008)],
         [(0,.068,.065),(1,.056,.054)],28,20,
         weightfn=lambda q,t,u:blend(lower,f'foot.{sd}',smoothstep(.85,1,t)) if t>.85 else {lower:1})
    shoe(b,sd,sgn,girl)

def hair_lock(b,name,mat,pts,w0,w1,thick=.55):
    # Helai rambut ribbon pipih: lebar di bidang layar, tebal tipis di Z,
    # permukaan depan cembung halus, ujung meruncing membulat.
    p=b.part(name,mat,'head');samples=16;across=7;front=[];back=[]
    for si in range(samples+1):
        t=si/samples;c=catmull(pts,t)
        c2=catmull(pts,min(1,t+.02));tan=vsub(c2,c) if t<1 else vsub(c,catmull(pts,t-.02))
        side=vnorm((-tan[1],tan[0],0)) if abs(tan[0])+abs(tan[1])>1e-6 else (1,0,0)
        prof=(.55+.45*math.sin(min(1,t*1.15)*math.pi*.72))*(1-smoothstep(.72,1,t)*.96)
        width=(w0+(w1-w0)*t)*prof
        fr=[];bk=[]
        for ai in range(across+1):
            f=ai/across*2-1
            dome=math.cos(f*math.pi/2)**1.5*.034
            q=vadd(c,vmul(side,f*width));q=(q[0],q[1],q[2]+dome)
            fr.append(p.add_v(q));bk.append(p.add_v((q[0],q[1],q[2]-(.012+.038*thick*math.cos(f*math.pi/2)**1.5))))
        front.append(fr);back.append(bk)
    for si in range(samples):
        for ai in range(across):
            p.quad(front[si][ai],front[si][ai+1],front[si+1][ai+1],front[si+1][ai])
            p.quad(back[si][ai],back[si+1][ai],back[si+1][ai+1],back[si][ai+1])
        p.quad(front[si][0],back[si][0],back[si+1][0],front[si+1][0])
        p.quad(front[si][-1],front[si+1][-1],back[si+1][-1],back[si][-1])
    return p

# ---------- girl ----------
def girl():
    b=Builder();head_and_face(b,True)
    # Rambut bob: cangkang belakang/samping berlapis (bukan bola dipotong kasar)
    ellipsoid(b,'rambut_belakang','hair_girl','head',(0,1.545,-.105),(.308,.355,.282),48,36,
              deform=lambda q,u,v:(q[0],q[1]-(.08*smoothstep(.25,-.35,q[2]) if q[1]<1.47 else 0),q[2]))
    ellipsoid(b,'rambut_atas','hair_girl','head',(0,1.635,-.045),(.302,.272,.292),48,36)
    ellipsoid(b,'rambut_kilau_atas','hair_girl_light','head',(-.09,1.765,.130),(.205,.090,.145),36,24)
    # poni 7 helai lebar berlapis, ujung runcing lembut di atas mata
    bangs=[(-.245,1.545,-.09,.072),(-.178,1.500,-.03,.080),(-.092,1.478,.012,.084),
           (0,1.522,.03,.078),(.092,1.478,.012,.084),(.178,1.500,-.03,.080),(.245,1.545,-.09,.072)]
    for i,(x,yend,lean,w) in enumerate(bangs):
        hair_lock(b,f'poni_{i}','hair_girl' if i%2==0 else 'hair_girl_light',
                  [(x*.55,1.83,.145),(x*.82,1.72,.260),(x,1.61,.298),(x+lean*.25,yend,.290)],w,w*.72,.42)
    # helai samping panjang sampai dagu/bahu, berlapis 3 tiap sisi
    for sd,sgn in (('r',1),('l',-1)):
        for i,(dx,yend,z,w) in enumerate(((.305,1.20,.09,.092),(.330,1.27,-.015,.100),(.315,1.34,-.11,.092))):
            hair_lock(b,f'rambut_samping_{sd}_{i}','hair_girl' if i!=1 else 'hair_girl_light',
                      [(.18*sgn,1.81,z*.4),(dx*sgn,1.66,z),((dx+.014)*sgn,1.44,z+.014),(dx*sgn,yend,z+.018)],w,w*.62,.58)
        # aksen putih kecil di sisi rambut seperti contoh
        ellipsoid(b,f'aksen_rambut_{sd}','white','head',(.322*sgn,1.48,.095),(.015,.065,.040),20,16)
    # torso crop ungu: loft halus, dada membulat, pinggang sempit
    loft_y(b,'torso','purple','chest',[
        (.825,0,.005,.185,.145),(.885,0,.012,.225,.175),(.955,0,.018,.245,.195),
        (1.025,0,.012,.225,.175),(1.085,0,.005,.175,.140),(1.125,0,0,.125,.105)],44,
        weightfn=lambda q,t,u:blend('hips','chest',smoothstep(.05,.45,t)))
    ellipsoid(b,'dada_r','purple','chest',(.098,.955,.125),(.108,.100,.070),32,24)
    ellipsoid(b,'dada_l','purple','chest',(-.098,.955,.125),(.108,.100,.070),32,24)
    loft_y(b,'kerah','purple_dark','chest',[(1.075,0,0,.128,.108),(1.145,0,0,.118,.100),(1.175,0,0,.108,.092)],36)
    tube(b,'ritsleting','dark','chest',[(0,1.16,.105),(0,1.02,.205),(0,.90,.195),(0,.835,.155)],
         [(0,.016,.010),(1,.016,.010)],16,24)
    for sd,sgn in (('r',1),('l',-1)):
        tube(b,f'jahitan_torso_{sd}','purple_dark','chest',
             [(.145*sgn,1.08,.135),(.175*sgn,.97,.165),(.150*sgn,.86,.145)],
             [(0,.007,.005),(1,.007,.005)],12,20)
        # trim lubang lengan gelap
        tube(b,f'trim_lengan_{sd}','dark','chest',
             [(.205*sgn,1.09,.055),(.245*sgn,1.015,.065),(.225*sgn,.95,.045)],
             [(0,.018,.014),(1,.018,.014)],16,18)
    # perut kulit + sabuk cokelat + pouch biru-abu
    loft_y(b,'perut','skin','hips',[(.735,0,.005,.175,.138),(.79,0,.008,.180,.142),(.845,0,.005,.185,.145)],40,
           weightfn=lambda q,t,u:blend('hips','spine',smoothstep(.35,.95,t)))
    loft_y(b,'sabuk','brown','hips',[(.705,0,0,.205,.162),(.745,0,0,.210,.166),(.775,0,0,.202,.160)],40)
    superellipsoid(b,'pouch','navy','hips',(0,.715,.175),(.062,.075,.038),.5,28,20)
    superellipsoid(b,'pouch_tutup','purple_dark','hips',(0,.765,.190),(.058,.028,.030),.5,24,16)
    arm(b,'r',1,False);arm(b,'l',-1,False)
    # rok putih/krem berlipit + panel luar krem terbuka seperti contoh
    loft_y(b,'rok','white','hips',[
        (.345,0,.01,.372,.286),(.45,0,.008,.345,.268),(.57,0,.005,.298,.234),
        (.66,0,0,.235,.188),(.725,0,0,.205,.165)],56,pleats=.018,
        weightfn=lambda q,t,u:{'hips':.82,'upperleg.r':.09,'upperleg.l':.09} if t<.25 else {'hips':1})
    loft_y(b,'rok_hem','cream_dark','hips',[(.330,0,.01,.379,.293),(.372,0,.01,.372,.286)],56,pleats=.018)
    for sd,sgn in (('r',1),('l',-1)):
        rows=[]
        for ri,(y,inner,outer,z) in enumerate(((.345,.095,.410,.270),(.48,.088,.382,.278),(.62,.080,.335,.260),(.725,.072,.270,.225))):
            row=[]
            for ci in range(7):
                f=ci/6;x=(inner+(outer-inner)*f)*sgn
                zz=z-.145*f*f+.014*math.sin(f*math.pi)
                row.append((x,y,zz))
            rows.append(row if sgn>0 else list(reversed(row)))
        panel(b,f'panel_rok_{sd}','cream','hips',rows,.020)
        # trim bawah panel
        tube(b,f'panel_trim_{sd}','cream','hips',
             [(.095*sgn,.355,.283),(.25*sgn,.352,.260),(.410*sgn,.360,.135)],
             [(0,.020,.014),(1,.020,.014)],16,20)
        # garis jahitan panel
        tube(b,f'panel_jahit_{sd}','brown','hips',
             [(.125*sgn,.39,.272),(.15*sgn,.57,.268),(.13*sgn,.70,.235)],
             [(0,.005,.004),(1,.005,.004)],10,20)
    panel(b,'rok_ujung_tengah','white','hips',[
        [(-.085,.285,.245),(0,.255,.265),(.085,.285,.245)],
        [(-.135,.405,.255),(0,.395,.275),(.135,.405,.255)]],.018)
    leg(b,'r',1,True);leg(b,'l',-1,True)
    return b

# ---------- boy ----------
def boy():
    b=Builder();head_and_face(b,False)
    # dasar rambut + banyak helai lebar menyapu (bukan cone tajam v36)
    ellipsoid(b,'rambut_belakang','hair_boy_dark','head',(0,1.545,-.070),(.308,.305,.272),48,36)
    ellipsoid(b,'rambut_atas','hair_boy','head',(0,1.625,-.045),(.298,.232,.278),48,36)
    locks=[
      # x awal, y awal, z, x ujung, y ujung, lebar, material
      (-.05,1.82,.10,-.34,1.91,.145,'hair_boy_light'),(.08,1.84,.08,.30,1.96,.15,'hair_boy'),
      (-.16,1.78,.16,-.43,1.79,.135,'hair_boy'),(.18,1.79,.15,.44,1.82,.14,'hair_boy_light'),
      (-.24,1.70,.18,-.46,1.66,.125,'hair_boy_dark'),(.25,1.71,.17,.47,1.68,.13,'hair_boy'),
      (-.10,1.74,.24,-.28,1.58,.125,'hair_boy_light'),(.02,1.76,.25,.05,1.585,.13,'hair_boy'),
      (.15,1.74,.23,.31,1.60,.12,'hair_boy_light'),(-.27,1.62,.16,-.42,1.48,.11,'hair_boy'),
      (.28,1.63,.15,.43,1.50,.115,'hair_boy_dark'),(-.05,1.86,-.10,-.22,2.00,.14,'hair_boy'),
      (.10,1.87,-.12,.24,2.01,.145,'hair_boy_light'),(0,1.80,-.24,-.05,1.94,.14,'hair_boy_dark'),
      (-.28,1.72,-.10,-.48,1.72,.12,'hair_boy'),(.29,1.73,-.11,.49,1.74,.125,'hair_boy_light'),
    ]
    for i,(x0,y0,z,x1,y1,w,mat) in enumerate(locks):
        mx=(x0+x1)/2;my=max(y0,y1)+.018
        hair_lock(b,f'spike_{i}',mat,[(x0*.80,y0-.075,z),(mx*.82,my-.105,z+.012),(x1*.82,y1-.070,z+.008)],w*.52,w*.26,.42)
    for sd,sgn in (('r',1),('l',-1)):
        hair_lock(b,f'rambut_samping_{sd}','hair_boy',
                  [(.22*sgn,1.73,.09),(.325*sgn,1.62,.09),(.332*sgn,1.47,.065)],.088,.050,.52)
    # rompi crop ungu + panel/tali hijau + kerah + ransel
    loft_y(b,'torso','purple','chest',[
        (.825,0,.005,.205,.158),(.885,0,.010,.240,.182),(.965,0,.014,.255,.195),
        (1.035,0,.010,.235,.180),(1.095,0,.004,.190,.148),(1.13,0,0,.140,.112)],44,
        weightfn=lambda q,t,u:blend('hips','chest',smoothstep(.05,.45,t)))
    for sd,sgn in (('r',1),('l',-1)):
        panel(b,f'panel_rompi_{sd}','green','chest',[
            [(.105*sgn,.845,.180),(.205*sgn,.845,.130),(.238*sgn,.855,.045)],
            [(.100*sgn,.965,.205),(.215*sgn,.965,.150),(.252*sgn,.965,.055)],
            [(.095*sgn,1.085,.170),(.195*sgn,1.085,.125),(.225*sgn,1.080,.045)]],.022)
        tube(b,f'tali_ransel_{sd}','green_dark','chest',
             [(.145*sgn,1.13,.120),(.165*sgn,1.00,.190),(.160*sgn,.87,.180)],
             [(0,.034,.020),(1,.034,.020)],20,22)
        tube(b,f'jahitan_rompi_{sd}','purple_dark','chest',
             [(.075*sgn,1.09,.175),(.085*sgn,.97,.205),(.080*sgn,.86,.185)],
             [(0,.006,.004),(1,.006,.004)],10,20)
    tube(b,'ritsleting','dark','chest',[(0,1.14,.125),(0,1.00,.212),(0,.87,.198),(0,.835,.170)],
         [(0,.017,.011),(1,.017,.011)],16,24)
    loft_y(b,'kerah','purple_light','chest',[(1.09,0,0,.145,.116),(1.155,0,0,.135,.108)],36)
    superellipsoid(b,'ransel','green_dark','chest',(0,.985,-.235),(.205,.245,.105),.55,36,28)
    superellipsoid(b,'ransel_tutup','brown','chest',(0,1.155,-.285),(.175,.085,.055),.55,32,22)
    for sd,sgn in (('r',1),('l',-1)):
        superellipsoid(b,f'ransel_samping_{sd}','green','chest',(.215*sgn,1.02,-.205),(.045,.16,.09),.55,24,20)
    loft_y(b,'perut','skin','hips',[(.735,0,.005,.185,.145),(.79,0,.008,.190,.148),(.845,0,.005,.198,.152)],40,
           weightfn=lambda q,t,u:blend('hips','spine',smoothstep(.35,.95,t)))
    arm(b,'r',1,True);arm(b,'l',-1,True)
    # sabuk + celana pendek krem lebar, lipatan bawah, saku
    loft_y(b,'sabuk','brown_dark','hips',[(.705,0,0,.215,.170),(.75,0,0,.220,.174),(.782,0,0,.212,.168)],40)
    superellipsoid(b,'gesper_sabuk','steel','hips',(0,.742,.188),(.058,.038,.018),.45,24,18)
    loft_y(b,'pinggul','cream','hips',[(.575,0,0,.255,.198),(.66,0,0,.265,.205),(.73,0,0,.235,.185)],44)
    for sd,sgn in (('r',1),('l',-1)):
        loft_y(b,f'celana_{sd}','cream',f'upperleg.{sd}',[
            (.405,.150*sgn,.008,.132,.118),(.50,.150*sgn,.008,.140,.125),
            (.62,.148*sgn,.005,.145,.130),(.70,.142*sgn,0,.138,.124)],40,
            weightfn=lambda q,t,u,sd=sd:blend('hips',f'upperleg.{sd}',smoothstep(.95,.35,t)))
        loft_y(b,f'celana_lipatan_{sd}','cream_dark',f'upperleg.{sd}',[
            (.385,.150*sgn,.008,.140,.126),(.435,.150*sgn,.008,.142,.128)],40)
        panel(b,f'saku_{sd}','cream_dark',f'upperleg.{sd}',[
            [(.105*sgn,.575,.168),(.205*sgn,.565,.125)],
            [(.100*sgn,.675,.172),(.215*sgn,.660,.118)]],.014)
        tube(b,f'jahitan_celana_{sd}','cream_dark',f'upperleg.{sd}',
             [(.055*sgn,.70,.190),(.060*sgn,.58,.198),(.065*sgn,.46,.190)],
             [(0,.006,.004),(1,.006,.004)],10,18)
    leg(b,'r',1,False);leg(b,'l',-1,False)
    return b


def loop_subdivide(part):
    """Loop subdivision 1 iterasi dgn boundary rule (Hoppe) + weld vertex
    duplikat (kutub ellipsoid dsb). Bobot skin diinterpolasi. Kompensasi
    shrink Loop 1,2% dari centroid agar siluet contoh tidak menyusut."""
    # weld
    key={};verts=[];weights=[];remap=[]
    for v,w in zip(part.v,part.w):
        k=(round(v[0],5),round(v[1],5),round(v[2],5),tuple(w[0]),tuple(round(x,4) for x in w[1]))
        if k not in key:
            key[k]=len(verts);verts.append(v);weights.append(w)
        remap.append(key[k])
    tris=[]
    for i in range(0,len(part.idx),3):
        t=tuple(remap[part.idx[i+j]] for j in range(3))
        if len(set(t))==3:tris.append(t)
    if not tris:return
    edges={}
    for ti,t in enumerate(tris):
        for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
            e=(min(a,b),max(a,b));edges.setdefault(e,[]).append((ti,t[3-(t.index(a)+t.index(b))] if False else [x for x in t if x!=a and x!=b][0]))
    nbr={i:set() for i in range(len(verts))};bnbr={i:set() for i in range(len(verts))}
    for (a,b),opp in edges.items():
        nbr[a].add(b);nbr[b].add(a)
        if len(opp)==1:bnbr[a].add(b);bnbr[b].add(a)
    def wmix(pairs):
        acc={}
        for wi,coef in pairs:
            js,ws=weights[wi]
            for j,w in zip(js,ws):
                if w>0:acc[j]=acc.get(j,0)+w*coef
        items=sorted(acc.items(),key=lambda x:-x[1])[:4];s=sum(x[1] for x in items) or 1
        return ([x[0] for x in items]+[0]*(4-len(items)),[x[1]/s for x in items]+[0]*(4-len(items)))
    def pmix(pairs):
        return tuple(sum(verts[i][m]*c for i,c in pairs) for m in range(3))
    new_v=[];new_w=[]
    for i in range(len(verts)):
        if bnbr[i]:
            pairs=[(i,.75)]+[(j,.25/len(bnbr[i])) for j in bnbr[i]]
        else:
            n=len(nbr[i]);beta=(5/8-(3/8+.25*math.cos(2*math.pi/n))**2)/n if n else 0
            pairs=[(i,1-n*beta)]+[(j,beta) for j in nbr[i]]
        new_v.append(pmix(pairs));new_w.append(wmix(pairs))
    eidx={}
    for (a,b),opp in edges.items():
        if len(opp)==1:pairs=[(a,.5),(b,.5)]
        else:pairs=[(a,3/8),(b,3/8),(opp[0][1],1/8),(opp[1][1],1/8)]
        eidx[(a,b)]=len(new_v);new_v.append(pmix(pairs));new_w.append(wmix(pairs))
    new_idx=[]
    for a,b,c in tris:
        ab=eidx[(min(a,b),max(a,b))];bc=eidx[(min(b,c),max(b,c))];ca=eidx[(min(c,a),max(c,a))]
        new_idx+=[a,ab,ca, ab,b,bc, ca,bc,c, ab,bc,ca]
    # kompensasi shrink
    cen=tuple(sum(v[m] for v in new_v)/len(new_v) for m in range(3))
    part.v=[tuple(cen[m]+(v[m]-cen[m])*1.012 for m in range(3)) for v in new_v]
    part.w=new_w;part.idx=new_idx

# ---------- GLB writer ----------
def normals(part):
    n=[[0,0,0] for _ in part.v]
    for i in range(0,len(part.idx),3):
        a,b,c=[part.v[part.idx[i+k]] for k in range(3)]
        fn=vcross(vsub(b,a),vsub(c,a))
        for k in range(3):
            j=part.idx[i+k]
            for m in range(3):n[j][m]+=fn[m]
    return [vnorm(tuple(x)) if any(x) else (0,1,0) for x in n]

def write_glb(builder,path):
    for _p in builder.parts:
        if len(_p.idx)//3>=140 and not _p.name.startswith(('poni_','spike_','rambut_samping')):loop_subdivide(_p)
    JPOSS={k:(x*.84,y,z*.88) for k,(x,y,z) in JPOS.items()}
    binbuf=bytearray();views=[];accessors=[]
    def append(data,ctype,atype,count,minmax=None):
        while len(binbuf)%4:binbuf.append(0)
        off=len(binbuf);binbuf.extend(data)
        views.append({'buffer':0,'byteOffset':off,'byteLength':len(data)})
        acc={'bufferView':len(views)-1,'componentType':ctype,'count':count,'type':atype}
        if minmax:acc['min'],acc['max']=minmax
        accessors.append(acc);return len(accessors)-1
    mat_names=sorted({p.mat for p in builder.parts});mat_idx={m:i for i,m in enumerate(mat_names)}
    materials=[]
    for m in mat_names:
        hexs,met,rough=MATS[m]
        materials.append({'name':m,'doubleSided':True,'pbrMetallicRoughness':{
            'baseColorFactor':[*srgb(hexs),1],'metallicFactor':met,'roughnessFactor':rough}})
    # Gabung per material: ~17 draw call/karakter, skinning per vertex tetap.
    meshes=[];nodes=[]
    for mat in mat_names:
        verts=[];nors=[];weights=[];idx=[]
        for p in builder.parts:
            if p.mat!=mat:continue
            off=len(verts);verts+=p.v;nors+=normals(p);weights+=p.w
            idx+=[i+off for i in p.idx]
        pos=[c for v in verts for c in v];nor=[c for v in nors for c in v]
        xs=[v[0] for v in verts];ys=[v[1] for v in verts];zs=[v[2] for v in verts]
        pa=append(struct.pack(f'<{len(pos)}f',*pos),5126,'VEC3',len(verts),([min(xs),min(ys),min(zs)],[max(xs),max(ys),max(zs)]))
        na=append(struct.pack(f'<{len(nor)}f',*nor),5126,'VEC3',len(verts))
        ja=append(bytes(x for js,ws in weights for x in js),5121,'VEC4',len(verts))
        wa=append(struct.pack(f'<{len(weights)*4}f',*[x for js,ws in weights for x in ws]),5126,'VEC4',len(verts))
        ia=append(struct.pack(f'<{len(idx)}I',*idx),5125,'SCALAR',len(idx))
        meshes.append({'name':'hero_'+mat,'primitives':[{'attributes':{'POSITION':pa,'NORMAL':na,'JOINTS_0':ja,'WEIGHTS_0':wa},'indices':ia,'material':mat_idx[mat]}]})
        nodes.append({'name':'hero_'+mat,'mesh':len(meshes)-1,'skin':0})
    base=len(nodes);jnode={}
    for name,pos,parent in JOINTS:
        pp=JPOSS[parent] if parent else (0,0,0)
        nodes.append({'name':name,'translation':[pos[i]-pp[i] for i in range(3)],'children':[]})
        jnode[name]=base+JIDX[name]
    for name,pos,parent in JOINTS:
        if parent:nodes[jnode[parent]]['children'].append(jnode[name])
    ibm=b''.join(struct.pack('<16f',1,0,0,0,0,1,0,0,0,0,1,0,-JPOSS[n][0],-JPOSS[n][1],-JPOSS[n][2],1) for n,_,_ in JOINTS)
    ibm_acc=append(ibm,5126,'MAT4',len(JOINTS))
    animations=[]
    for cname,keys in CLIPS.items():
        times=[k[0] for k in keys]
        tacc=append(struct.pack(f'<{len(times)}f',*times),5126,'SCALAR',len(times),([min(times)],[max(times)]))
        samplers=[];channels=[]
        for jn in sorted({j for _,pose,_ in keys for j in pose}):
            vals=[]
            for _,pose,_ in keys:vals+=quat(*pose.get(jn,(0,0,0)))
            vacc=append(struct.pack(f'<{len(vals)}f',*vals),5126,'VEC4',len(keys))
            samplers.append({'input':tacc,'output':vacc,'interpolation':'LINEAR'})
            channels.append({'sampler':len(samplers)-1,'target':{'node':jnode[jn],'path':'rotation'}})
        hp=JPOSS['hips'];vals=[]
        for _,_,off in keys:vals+=[hp[0]+off[0],hp[1]+off[1],hp[2]+off[2]]
        vacc=append(struct.pack(f'<{len(vals)}f',*vals),5126,'VEC3',len(keys))
        samplers.append({'input':tacc,'output':vacc,'interpolation':'LINEAR'})
        channels.append({'sampler':len(samplers)-1,'target':{'node':jnode['hips'],'path':'translation'}})
        animations.append({'name':cname,'samplers':samplers,'channels':channels})
    g={'asset':{'version':'2.0','generator':'Arcadia hero v38 Loop-subdivision smooth mesh'},
       'scene':0,'scenes':[{'nodes':list(range(base))+[jnode['hips']]}],
       'nodes':nodes,'meshes':meshes,'materials':materials,
       'skins':[{'name':'arcadia_rig','joints':[jnode[n] for n,_,_ in JOINTS],'skeleton':jnode['hips'],'inverseBindMatrices':ibm_acc}],
       'animations':animations,'accessors':accessors,'bufferViews':views,
       'buffers':[{'byteLength':len(binbuf)}]}
    js=json.dumps(g,separators=(',',':')).encode();js+=b' '*((4-len(js)%4)%4)
    bb=bytes(binbuf);bb+=b'\0'*((4-len(bb)%4)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(bb)))
        f.write(struct.pack('<I',len(js))+b'JSON'+js)
        f.write(struct.pack('<I',len(bb))+b'BIN\0'+bb)
    verts=sum(len(p.v) for p in builder.parts);tris=sum(len(p.idx)//3 for p in builder.parts)
    print(path,os.path.getsize(path),'bytes parts',len(builder.parts),'verts',verts,'tris',tris)

if __name__=='__main__':
    write_glb(boy(),os.path.join(ROOT,'www/models/hero_cowok.glb'))
    write_glb(girl(),os.path.join(ROOT,'www/models/hero_cewek.glb'))
