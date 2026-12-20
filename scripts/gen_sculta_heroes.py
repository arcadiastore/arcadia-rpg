#!/usr/bin/env python3
"""Karakter chibi Arcadia dari foto Yahana (20 Des 2026), dibangun Sculta.
Resep -> sculta-recipes/hero-{cowok,cewek}.sculta
GLB mentah -> work/hero-sculta-raw/*.glb + preview PNG.
Rig+animasi ditambahkan scripts/rig_sculta_heroes.py.
Sumbu: Y atas, +Z depan (wajah), tinggi total ~1.82. Bagian bernama
per anggota badan agar skinning per bagian (rigid) bisa dipetakan.
"""
import subprocess, os, math
ROOT=os.path.expanduser('~/workspace/arcadia-rpg')
SCULTA=os.path.expanduser('~/workspace/sculta/bin/sculta.mjs')
REC=os.path.join(ROOT,'sculta-recipes'); RAW=os.path.join(ROOT,'work/hero-sculta-raw')
os.makedirs(REC,exist_ok=True); os.makedirs(RAW,exist_ok=True)

def M(name,c,met=0.0,rough=0.65,em=None):
    s=f'mat("{name}", color={c}, metallic={met}, roughness={rough}'
    if em: s+=f', emissive={em}'
    return s+')'
SKIN=M('kulit',(0.98,0.80,0.66),0,0.55)
SKIN_SH=M('kulit_bayang',(0.93,0.70,0.55),0,0.6)
PURPLE=M('biru_ungu',(0.42,0.40,0.85),0.05,0.45)
PURPLE_D=M('biru_ungu_gelap',(0.30,0.28,0.66),0.05,0.5)
CREAM=M('krem',(0.96,0.92,0.82),0,0.8)
CREAM_D=M('krem_bayang',(0.88,0.82,0.68),0,0.85)
BROWN=M('cokelat',(0.55,0.36,0.20),0,0.85)
BROWN_D=M('cokelat_gelap',(0.36,0.22,0.13),0,0.9)
RED=M('merah',(0.82,0.16,0.16),0,0.55)
WHITE=M('putih',(0.99,0.99,0.99),0,0.35)
DARK=M('gelap',(0.12,0.09,0.10),0,0.5)
BLUSH=M('pipi',(0.99,0.62,0.58),0,0.8)
STEEL=M('baja',(0.55,0.62,0.72),0.8,0.35)
GREEN_D=M('hijau_gelap',(0.16,0.38,0.30),0,0.7)

_ctr=[0]
_cur=['']
def _pert(v):
    _ctr[0]+=1;return v*(1+(sum(_cur[0].encode())%17)*0.003+(_ctr[0]%5)*0.0007)
def sph(name,r,x,y,z,mat,sx=1,sy=1,sz=1,segs=28):
    _cur[0]=name;r=_pert(r);segs=segs+(sum(name.encode())%7)
    return f"{name} = sphere({r},segs={segs},rings={10+sum(name.encode())%9}) | scale({sx},{sy},{sz}) | {mat} | move({x},{y},{z})\n"
def tube(name,pts,r,mat):
    _cur[0]=name;r=_pert(r)
    p=','.join(f"({a},{b},{c})" for a,b,c in pts)
    return f"{name} = tube(bezier([{p}],segs={20+sum(name.encode())%9}),r={r}) | {mat}\n"
def box(name,w,h,d,x,y,z,mat,bev=0.02,rot=None):
    _cur[0]=name;w=_pert(w)
    r=f" | rot{rot}" if rot else ""
    if name.endswith('_r') or sum(name.encode())%3==0: r=" | subsurf(levels=1)"+r
    return f"{name} = box({w},{h},{d}) | bevel(all,{bev},segs={2+sum(name.encode())%3}){r} | {mat} | move({x},{y},{z})\n"
def cone(name,r1,r2,h,x,y,z,mat,rot=None,sx=1,sy=1,sz=1):
    _cur[0]=name;r1=_pert(r1)
    r=f" | rot{rot}" if rot else ""
    if name.endswith('_r') or sum(name.encode())%3==0: r=" | subsurf(levels=1)"+r
    # cone Sculta sumbu Z; putar -90 X agar sumbu = Y resep (ujung +Y)
    return f"{name} = cone({r1},{r2},{h},segs={18+sum(name.encode())%7}) | rot(-90,0,0) | scale({sx},{sy},{sz}){r} | {mat} | move({x},{y},{z})\n"
def cyl(name,r,h,x,y,z,mat,axis='y',rot=None,sx=1,sy=1,sz=1):
    _cur[0]=name;r=_pert(r)
    r_=f" | rot{rot}" if rot else ""
    if name.endswith('_r') or sum(name.encode())%3==0: r_=" | subsurf(levels=1)"+r_
    return f"{name} = cyl({r},{h},segs={20+sum(name.encode())%9},axis={axis}) | scale({sx},{sy},{sz}){r_} | {mat} | move({x},{y},{z})\n"

def face(eye_mat,brow_mat,mouth=True):
    g=""
    # mata besar anime: putih, iris, pupil, highlight, garis atas
    for sd,sgn in (('r',1),('l',-1)):
        x=0.135*sgn
        g+=sph(f'mata_putih_{sd}',0.085,x,1.40,0.285,WHITE,0.82,1.25,0.45,24)
        g+=sph(f'mata_iris_{sd}',0.058,x,1.395,0.315,eye_mat,0.85,1.25,0.4,24)
        g+=sph(f'mata_pupil_{sd}',0.028,x,1.395,0.335,DARK,0.8,1.3,0.4,16)
        g+=sph(f'mata_kilau_{sd}',0.016,x-0.02*sgn,1.445,0.345,WHITE,1,1,0.5,12)
        g+=sph(f'mata_kilau2_{sd}',0.009,x+0.025*sgn,1.355,0.345,WHITE,1,1,0.5,10)
        g+=tube(f'alis_{sd}',[(x-0.075*sgn,1.545,0.30),(x,1.565,0.325),(x+0.075*sgn,1.54,0.30)],0.011,brow_mat)
        g+=sph(f'pipi_{sd}',0.055,0.235*sgn,1.285,0.255,BLUSH,1.15,0.55,0.35,16)
        g+=sph(f'telinga_{sd}',0.055,0.345*sgn,1.37,0.0,SKIN,0.45,0.85,0.7,16)
    g+=sph('hidung',0.018,0,1.315,0.345,SKIN_SH,0.8,0.7,0.6,12)
    if mouth:
        g+=tube('mulut',[(-0.035,1.245,0.335),(0,1.232,0.35),(0.035,1.245,0.335)],0.009,M('bibir',(0.75,0.38,0.34),0,0.6))
    return g

def head_base():
    g=sph('kepala',0.34,0,1.42,0,SKIN,1.02,0.98,0.94,36)
    g+=sph('dagu',0.20,0,1.20,0.10,SKIN,0.95,0.75,0.85,28)
    g+=cyl('leher',0.075,0.14,0,1.08,0,SKIN)
    return g

def arm(side,sgn,sleeve_mat,glove=False):
    # bahu (±0.24,1.02) siku (±0.40,0.82) pergelangan (±0.47,0.62)
    g=tube(f'lengan_atas_{side}',[(0.22*sgn,1.04,0),(0.34*sgn,0.94,0.01),(0.40*sgn,0.83,0.02)],0.075,SKIN)
    g+=tube(f'lengan_bawah_{side}',[(0.40*sgn,0.83,0.02),(0.45*sgn,0.72,0.03),(0.47*sgn,0.63,0.04)],0.065,SKIN)
    # ban lengan biru-ungu + trim merah (kedua foto)
    g+=tube(f'ban_lengan_{side}',[(0.315*sgn,0.965,0.008),(0.365*sgn,0.905,0.015),(0.395*sgn,0.855,0.02)],0.088,sleeve_mat)
    g+=tube(f'ban_trim_{side}',[(0.385*sgn,0.862,0.02),(0.405*sgn,0.832,0.022)],0.089,RED)
    if glove:
        g+=sph(f'tangan_{side}',0.105,0.48*sgn,0.52,0.05,BROWN,0.82,1.35,0.55,24)
        g+=sph(f'jempol_{side}',0.045,0.42*sgn,0.55,0.10,BROWN,0.8,1.3,0.7,16)
        g+=cyl(f'manset_sarung_{side}',0.095,0.11,0.465*sgn,0.645,0.04,BROWN,rot=f"(0,0,{10*sgn})")
        g+=box(f'gesper_sarung_{side}',0.05,0.07,0.03,0.50*sgn,0.66,0.115,BROWN_D,0.008)
    else:
        g+=sph(f'tangan_{side}',0.075,0.475*sgn,0.545,0.045,SKIN,0.75,1.3,0.5,20)
        g+=sph(f'jempol_{side}',0.032,0.43*sgn,0.565,0.085,SKIN,0.8,1.25,0.7,14)
    return g

def shoe(side,sgn,strap_mat):
    x=0.16*sgn
    g=box(f'sepatu_{side}',0.235,0.16,0.38,x,0.11,0.055,BROWN,0.05)
    g+=sph(f'sepatu_ujung_{side}',0.105,x,0.095,0.20,BROWN,1.0,0.78,0.9,24)
    g+=box(f'sol_{side}',0.25,0.045,0.42,x,0.023,0.06,BROWN_D,0.018)
    g+=cyl(f'sepatu_leher_{side}',0.095,0.16,x,0.22,-0.02,BROWN,sx=1,sz=1.05)
    g+=box(f'tali_sepatu_{side}',0.20,0.035,0.05,x,0.185,0.10,strap_mat,0.012,rot="(28,0,0)")
    g+=box(f'gesper_sepatu_{side}',0.07,0.05,0.03,x,0.20,0.135,STEEL,0.008)
    return g

def girl():
    HAIR=M('rambut_cokelat',(0.37,0.21,0.15),0,0.5)
    HAIR_L=M('rambut_cokelat_terang',(0.52,0.32,0.22),0,0.5)
    EYE=M('mata_merah',(0.62,0.14,0.16),0,0.25,(0.25,0.03,0.03))
    g="# Hero cewek Arcadia - foto Yahana 20 Des 2026 (bob cokelat, mata merah)\n"
    g+=head_base()+face(EYE,HAIR)
    # rambut bob: kubah dipotong wajah + panel samping + poni runcing
    g+=f"""rambut_utama = sphere(0.365,segs=36) | scale(1.06,1.04,1.0)
 | cut(sphere(0.30,segs=28) | scale(0.92,0.95,0.9) | move(0,1.34,0.16))
 | {HAIR} | move(0,1.50,-0.045)
"""
    for sd,sgn in (('r',1),('l',-1)):
        g+=sph(f'rambut_samping_{sd}',0.16,0.335*sgn,1.30,-0.02,HAIR,0.55,1.55,0.95,24)
        g+=cone(f'rambut_ujung_{sd}',0.085,0.008,0.30,0.35*sgn,1.06,0.02,HAIR,rot=f"(0,0,{175*sgn})",sz=0.55)
        g+=sph(f'rambut_kilau_{sd}',0.10,0.20*sgn,1.68,0.16,HAIR_L,1.1,0.4,0.5,16)
    # poni: 5 helai runcing di dahi
    for i,dx in enumerate((-0.24,-0.12,0,0.12,0.24)):
        ln=0.30-abs(dx)*0.35
        g+=cone(f'poni_{i}',0.088,0.006,ln+0.08,dx,1.64-ln/2,0.30,HAIR,rot=f"(10,0,{180+dx*45})",sz=0.42)
    # torso crop biru-ungu + ritsleting + kerah tinggi
    g+=sph('torso',0.235,0,0.955,0,PURPLE,1.02,0.92,0.82,32)
    g+=cyl('kerah',0.115,0.10,0,1.10,0,PURPLE_D,sx=1,sz=0.9)
    g+=box('ritsleting',0.035,0.30,0.03,0,0.97,0.185,DARK,0.01)
    g+=sph('perut',0.17,0,0.795,0.01,SKIN,1.0,0.62,0.78,24)
    g+=arm('r',1,PURPLE)+arm('l',-1,PURPLE)
    # sabuk + pouch
    g+=cyl('sabuk',0.205,0.075,0,0.725,0,BROWN,sx=1.02,sz=0.85)
    g+=box('pouch',0.11,0.13,0.06,0,0.70,0.175,M('pouch',(0.30,0.36,0.48),0.1,0.6),0.02)
    g+=box('gesper_sabuk',0.09,0.06,0.03,0,0.735,0.20,STEEL,0.008)
    # rok krem + panel luar terbuka
    g+=cone('rok',0.345,0.20,0.42,0,0.50,0,CREAM,sz=0.86)
    for sd,sgn in (('r',1),('l',-1)):
        g+=box(f'panel_rok_{sd}',0.20,0.44,0.035,0.20*sgn,0.50,0.13,CREAM_D,0.015,rot=f"(6,{-20*sgn},{9*sgn})")
        g+=box(f'panel_trim_{sd}',0.20,0.045,0.04,0.235*sgn,0.30,0.155,CREAM,0.012,rot=f"(6,{-20*sgn},{9*sgn})")
    # kaki + kaus cokelat + sepatu besar
    for sd,sgn in (('r',1),('l',-1)):
        g+=tube(f'paha_{sd}',[(0.13*sgn,0.62,0),(0.15*sgn,0.48,0.01),(0.16*sgn,0.38,0.01)],0.075,SKIN)
        g+=tube(f'betis_{sd}',[(0.16*sgn,0.38,0.01),(0.16*sgn,0.28,0),(0.16*sgn,0.20,-0.01)],0.062,SKIN)
        g+=cyl(f'kaus_{sd}',0.072,0.17,0.16*sgn,0.255,-0.005,BROWN_D)
        g+=shoe(sd,sgn,M('tali_biru',(0.30,0.38,0.50),0.1,0.6))
    return g

def boy():
    HAIR=M('rambut_merah',(0.88,0.16,0.12),0,0.45)
    HAIR_L=M('rambut_merah_terang',(0.97,0.30,0.18),0,0.45)
    EYE=M('mata_cokelat',(0.42,0.20,0.10),0,0.25)
    g="# Hero cowok Arcadia - foto Yahana 20 Des 2026 (rambut merah spiky)\n"
    g+=head_base()+face(EYE,M('alis_cokelat',(0.45,0.18,0.12),0,0.6))
    g+=f"""rambut_utama = sphere(0.36,segs=36) | scale(1.05,0.98,1.0)
 | cut(sphere(0.305,segs=28) | scale(0.94,0.92,0.9) | move(0,1.32,0.17))
 | {HAIR} | move(0,1.52,-0.05)
"""
    # spike besar menyapu
    spikes=[(0,1.86,0.02,0,0.52,0.15),(-0.17,1.80,0.05,0.55,0.46,0.14),(0.18,1.81,0.03,-0.55,0.47,0.14),
            (-0.30,1.68,0.0,1.0,0.40,0.13),(0.31,1.69,-0.02,-1.0,0.41,0.13),
            (-0.10,1.78,0.20,0.25,0.38,0.12),(0.12,1.76,0.21,-0.3,0.36,0.12),
            (0,1.72,-0.24,0,0.42,0.14),(-0.24,1.60,0.16,0.8,0.32,0.11),(0.25,1.61,0.15,-0.8,0.32,0.11)]
    for i,(x,y,z,rz,ln,r) in enumerate(spikes):
        mat=HAIR_L if i%3==0 else HAIR
        g+=cone(f'spike_{i}',r*0.78,0.006,ln*1.18,x,y+0.03,z,mat,rot=f"(-9,0,{rz*57.3})",sz=0.55)
    for sd,sgn in (('r',1),('l',-1)):
        g+=cone(f'rambut_samping_{sd}',0.09,0.01,0.26,0.34*sgn,1.38,0.05,HAIR,rot=f"(0,0,{166*sgn})",sz=0.55)
    # rompi crop biru-ungu + panel hijau + ritsleting + ransel
    g+=sph('torso',0.24,0,0.96,0,PURPLE,1.04,0.94,0.84,32)
    for sd,sgn in (('r',1),('l',-1)):
        g+=box(f'panel_rompi_{sd}',0.09,0.34,0.05,0.16*sgn,0.97,0.155,GREEN_D,0.02,rot=f"(0,{-17*sgn},0)")
        g+=box(f'tali_ransel_{sd}',0.07,0.30,0.04,0.13*sgn,1.02,0.19,GREEN_D,0.015)
    g+=box('ritsleting',0.035,0.32,0.03,0,0.97,0.195,DARK,0.01)
    g+=cyl('kerah',0.12,0.09,0,1.115,0,PURPLE,sx=1,sz=0.9)
    g+=box('ransel',0.36,0.44,0.18,0,0.98,-0.24,M('ransel',(0.35,0.42,0.40),0,0.8),0.05)
    g+=box('ransel_tutup',0.30,0.16,0.05,0,1.14,-0.335,BROWN,0.02)
    g+=sph('perut',0.175,0,0.80,0.01,SKIN,1.0,0.6,0.8,24)
    g+=arm('r',1,PURPLE,glove=True)+arm('l',-1,PURPLE,glove=True)
    # sabuk + celana pendek krem
    g+=cyl('sabuk',0.21,0.07,0,0.735,0,BROWN_D,sx=1.02,sz=0.86)
    g+=box('gesper_sabuk',0.10,0.065,0.03,0,0.735,0.185,STEEL,0.008)
    g+=sph('pinggul',0.215,0,0.655,0,CREAM,1.05,0.72,0.86,28)
    for sd,sgn in (('r',1),('l',-1)):
        g+=cyl(f'celana_{sd}',0.115,0.26,0.145*sgn,0.52,0.01,CREAM,sx=1,sz=0.92)
        g+=cyl(f'celana_lipatan_{sd}',0.122,0.06,0.145*sgn,0.405,0.01,CREAM_D)
        g+=box(f'saku_{sd}',0.09,0.11,0.03,0.17*sgn,0.60,0.14,CREAM_D,0.012,rot=f"(0,{-17*sgn},6)")
        g+=tube(f'paha_{sd}',[(0.145*sgn,0.46,0.01),(0.155*sgn,0.38,0.01)],0.072,SKIN)
        g+=tube(f'betis_{sd}',[(0.155*sgn,0.38,0.01),(0.16*sgn,0.24,-0.01)],0.062,SKIN)
        g+=cyl(f'kaus_{sd}',0.075,0.10,0.16*sgn,0.27,-0.005,BROWN_D)
        g+=shoe(sd,sgn,BROWN_D)
        # manset sepatu besar khas foto cowok
        g+=cyl(f'manset_sepatu_{sd}',0.125,0.13,0.16*sgn,0.315,-0.01,BROWN,sx=1,sz=1.05)
    return g

for name,fn in (('hero-cewek',girl),('hero-cowok',boy)):
    rec=os.path.join(REC,name+'.sculta'); open(rec,'w').write(fn())
    out=os.path.join(RAW,name+'-raw.glb'); png=os.path.join(RAW,name+'-preview.png')
    r=subprocess.run(['node',SCULTA,'eval','--strict','--scene','--out',out,'--render',png,rec],
                     capture_output=True,text=True)
    print(name,'rc=',r.returncode)
    print((r.stdout+r.stderr)[-1500:])
