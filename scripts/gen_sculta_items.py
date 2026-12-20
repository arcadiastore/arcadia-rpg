#!/usr/bin/env python3
"""Generate all Sculta item recipes for Arcadia RPG v35.
Recipes -> sculta-recipes/*.sculta ; GLB -> www/models/sculta/*.glb
Preview -> work/sculta-preview/*.png ; manifest -> www/models/sculta/manifest.json
"""
import subprocess, json, os, sys
ROOT=os.path.expanduser('~/workspace/arcadia-rpg')
SCULTA=os.path.expanduser('~/workspace/sculta/bin/sculta.mjs')
REC=os.path.join(ROOT,'sculta-recipes'); GLB=os.path.join(ROOT,'www/models/sculta')
PREV=os.path.join(ROOT,'work/sculta-preview')
for d in (REC,GLB,PREV): os.makedirs(d,exist_ok=True)

def M(name,c,met=0.2,rough=0.5,em=None):
    s=f'mat("{name}", color={c}, metallic={met}, roughness={rough}'
    if em: s+=f', emissive={em}'
    return s+')'
STEEL=M('baja',(0.78,0.83,0.90),0.95,0.25); GOLD=M('emas',(0.92,0.70,0.25),0.95,0.3)
DARK=M('gelap',(0.25,0.18,0.14),0.1,0.85); WOOD=M('kayu',(0.55,0.36,0.20),0,0.85)
LEATHER=M('kulit',(0.45,0.27,0.15),0,0.9)
def gem(c): return M('permata',c,0.1,0.15,tuple(x*0.55 for x in c))
def col(c,met=0.3,rough=0.5,em=None): return M('warna',c,met,rough,em)

# ---------- templates (sumbu senjata = Y, gagang di origin) ----------
def sword(blade_c=(0.78,0.83,0.90),wing=False,flame=False):
    g=f'''
bilah = extrude2d([(-0.04,0),(0.04,0),(0.038,0.45),(0.03,0.78),(0.012,0.95),(0,1.0),(-0.012,0.95),(-0.03,0.78),(-0.038,0.45)],-0.008,0.008)
 | bevel(all,0.004,segs=2) | {M("bilah",blade_c,0.9,0.25)} | move(0,0.16,0)
gagang = cyl(0.024,0.24,segs=16,axis=y) | {LEATHER} | move(0,-0.02,0)
pommel = sphere(0.04,segs=16) | {GOLD} | move(0,-0.16,0)
permata = icosphere(0.028,subdiv=1) | {gem((0.85,0.1,0.15))} | move(0,-0.21,0)
'''
    if wing:
        g+='''
_sayap = extrude2d([(0.01,0.16),(0.09,0.24),(0.19,0.30),(0.29,0.32),(0.33,0.28),(0.28,0.22),(0.24,0.24),(0.19,0.18),(0.14,0.20),(0.09,0.14),(0.01,0.08)],-0.005,0.005)
 | bevel(all,0.003,segs=2) | '''+M('membran',(0.55,0.15,0.13),0.15,0.55)+'''
sayap_kiri = _sayap | mirror(x)
_tulang = tube(bezier([(0.015,0.15,0.008),(0.14,0.27,0.008),(0.26,0.32,0.008),(0.325,0.275,0.008)],segs=24),r=0.009) | '''+GOLD+'''
tulang_kiri = _tulang | mirror(x)
pusat = sphere(0.045,segs=16) | scale(1.25,0.85,0.8) | '''+GOLD+''' | move(0,0.13,0)
'''
    elif flame:
        g+='''
pelindung = box(0.30,0.06,0.07) | bevel(all,0.02,segs=2) | '''+M('api',(0.95,0.42,0.08),0.3,0.4,(0.6,0.2,0.02))+''' | move(0,0.14,0)
_jilat = cone(0.035,0.004,0.22,segs=10) | '''+M('api',(0.98,0.55,0.1),0.2,0.4,(0.7,0.25,0.02))+''' | rot(0,0,-0.7) | move(0.17,0.22,0)
jilat_kiri = _jilat | mirror(x)
'''
    else:
        g+='''
pelindung = box(0.28,0.05,0.06) | bevel(all,0.018,segs=2) | '''+GOLD+''' | move(0,0.14,0)
'''
    return g

def axe(head_c=(0.78,0.83,0.90)):
    return f'''
gagang = cyl(0.028,1.15,segs=14,axis=y) | {WOOD} | move(0,0.25,0)
kepala = extrude2d([(0.02,0.55),(0.34,0.72),(0.40,0.95),(0.30,1.12),(0.02,1.02)],-0.03,0.03)
 | bevel(all,0.012,segs=2) | {M("kepala",head_c,0.9,0.3)}
sisi = extrude2d([(-0.02,0.62),(-0.22,0.78),(-0.24,0.98),(-0.02,1.0)],-0.025,0.025)
 | bevel(all,0.01,segs=2) | {M("kepala",head_c,0.9,0.3)}
pengikat = cyl(0.045,0.16,segs=14,axis=y) | {GOLD} | move(0,0.82,0)
permata = icosphere(0.045,subdiv=1) | {gem((0.85,0.1,0.15))} | move(0,0.82,0.05)
pommel = sphere(0.04,segs=14) | {GOLD} | move(0,-0.35,0)
'''
def staff(top='crystal',c=(0.65,0.4,0.95)):
    topgeo={'crystal':f'permata = icosphere(0.13,subdiv=1) | scale(1,1.6,1) | {gem(c)} | move(0,1.05,0)',
      'skull':f'tengkorak = sphere(0.13,segs=16) | scale(0.9,1.05,0.95) | {M("tulang",(0.92,0.88,0.78),0,0.7)} | move(0,1.02,0)\n_mata = sphere(0.028,segs=10) | {gem((0.9,0.15,0.1))} | move(0.05,1.04,0.11)\nmata_kiri = _mata | mirror(x)',
      'star':f'bintang = icosphere(0.11,subdiv=0) | scale(1,1,0.45) | {gem((1.0,0.82,0.25))} | move(0,1.05,0)\n_lengan = cone(0.035,0.005,0.30,segs=8) | {GOLD} | rot(0,0,-1.1) | move(0.16,1.05,0)\nlengan_kiri = _lengan | mirror(x)'}[top]
    return f'''
gagang = cyl(0.026,1.5,segs=14,axis=y) | {WOOD} | move(0,0.25,0)
lilitan = thread(0.027,0.034,0.05,6) | rot(90,0,0) | {GOLD} | move(0,0.82,0)
cincin = torus(0.16,0.022,segs=24,rings=10) | {GOLD} | move(0,1.05,0)
{topgeo}
pommel = sphere(0.04,segs=14) | {GOLD} | move(0,-0.52,0)
'''
def bow(c=(0.55,0.36,0.20),gemc=(0.85,0.1,0.15)):
    return f'''
busur = tube(bezier([(0,-0.75,0),(0.34,-0.38,0),(0.42,0,0),(0.34,0.38,0),(0,0.75,0)],segs=36),r=0.03) | {M("busur",c,0.3,0.5)}
tali = tube([ (0,-0.75,0),(0,0.75,0)],r=0.006) | {M("tali",(0.92,0.9,0.82),0,0.8)}
pegangan = cyl(0.04,0.22,segs=12,axis=y) | {LEATHER} | move(0.42,0,0)
permata = icosphere(0.05,subdiv=1) | {gem(gemc)} | move(0.46,0,0)
_ujung = sphere(0.045,segs=12) | {GOLD} | move(0,0.75,0)
ujung_bawah = _ujung | mirror(y)
'''
def dagger(c=(0.3,0.2,0.45)):
    return f'''
bilah = extrude2d([(-0.035,0),(0.035,0),(0.02,0.34),(0,0.46),(-0.02,0.34)],-0.007,0.007)
 | bevel(all,0.004,segs=2) | {M("bilah",c,0.85,0.3)} | move(0,0.10,0)
pelindung = box(0.18,0.04,0.05) | bevel(all,0.015,segs=2) | {GOLD} | move(0,0.09,0)
gagang = cyl(0.022,0.18,segs=12,axis=y) | {DARK} | move(0,-0.02,0)
pommel = icosphere(0.032,subdiv=1) | {gem((0.65,0.4,0.95))} | move(0,-0.14,0)
'''
def spear(trident=False,c=(0.78,0.83,0.90)):
    extra=''
    if trident:
        extra=f'''
_samping = tube(bezier([(0,0.78,0),(0.16,0.92,0),(0.17,1.18,0)],segs=20),r=0.018) | {M("mata",c,0.9,0.25)}
samping_kiri = _samping | mirror(x)
_ujung_s = cone(0.035,0.004,0.20,segs=10) | {M("mata",c,0.9,0.25)} | move(0.17,1.27,0)
ujung_kiri = _ujung_s | mirror(x)
'''
    return f'''
gagang = cyl(0.026,1.6,segs=14,axis=y) | {WOOD} | move(0,0.1,0)
mata = cone(0.055,0.004,0.42,segs=12) | scale(1,1,0.4) | {M("mata",c,0.9,0.25)} | move(0,1.08,0)
pengikat = cyl(0.042,0.14,segs=14,axis=y) | {GOLD} | move(0,0.84,0)
{extra}
pommel = sphere(0.04,segs=12) | {GOLD} | move(0,-0.72,0)
'''
def shield(c=(0.65,0.72,0.82),gemc=(0.25,0.55,0.95),horn=False):
    h=f'''
_ tanduk = cone(0.05,0.008,0.4,segs=10) | {M("tulang",(0.92,0.88,0.78),0,0.7)} | rot(0,0,-0.8) | move(0.42,0.42,0)
tanduk_kiri = _tanduk | mirror(x)
''' if horn else ''
    h=h.replace('_ tanduk','_tanduk')
    return f'''
disc = cyl(0.5,0.07,segs=28,axis=z) | {M("perisai",c,0.85,0.35)} | move(0,0.3,0)
rim = torus(0.5,0.045,segs=32,rings=10) | {GOLD} | move(0,0.3,0.02)
boss = sphere(0.16,segs=16) | scale(1,1,0.55) | {GOLD} | move(0,0.3,0.06)
permata = icosphere(0.09,subdiv=1) | {gem(gemc)} | move(0,0.3,0.15)
{h}
'''
def book(c=(0.45,0.3,0.75)):
    return f'''
_sampul = box(0.34,0.48,0.05) | bevel(all,0.015,segs=2) | {M("sampul",c,0.2,0.6)} | rot(0,-0.42,0) | move(0.17,0.3,0)
sampul_kiri = _sampul | mirror(x)
_halaman = box(0.30,0.44,0.04) | {M("halaman",(0.96,0.91,0.80),0,0.9)} | rot(0,-0.42,0) | move(0.165,0.3,0.04)
halaman_kiri = _halaman | mirror(x)
permata = icosphere(0.08,subdiv=1) | {gem((0.65,0.4,0.95))} | move(0,0.38,0.14)
orbit = torus(0.34,0.02,segs=28,rings=8) | rot(1.2,0,0) | {GOLD} | move(0,0.3,0)
'''
def orb(c=(0.45,0.85,0.95)):
    return f'''
inti = icosphere(0.22,subdiv=1) | scale(1,1.35,1) | {gem(c)} | move(0,0.42,0)
cincin = torus(0.33,0.03,segs=28,rings=10) | rot(1.2,0,0.4) | {GOLD} | move(0,0.42,0)
gagang = cyl(0.04,0.3,segs=12,axis=y) | {DARK} | move(0,0.02,0)
pommel = sphere(0.05,segs=12) | {GOLD} | move(0,-0.15,0)
'''
def helm(c=(0.7,0.75,0.85),horn=False):
    h=f'''
_tanduk = tube(bezier([(0.42,0.18,0),(0.62,0.34,0),(0.66,0.62,0)],segs=20),r=0.055) | {M("tulang",(0.92,0.88,0.78),0,0.7)}
tanduk_kiri = _tanduk | mirror(x)
''' if horn else ''
    return f'''
kubah = sphere(0.5,segs=24) | scale(1,0.82,0.94) | {M("helm",c,0.85,0.35)} | move(0,0.12,0)
brim = cyl(0.52,0.09,segs=24,axis=y) | scale(1,1,0.94) | {GOLD} | move(0,-0.02,0)
crest = box(0.07,0.2,0.62) | bevel(all,0.03,segs=2) | {M("crest",(0.9,0.3,0.35),0.1,0.7)} | move(0,0.55,0)
_pipi = box(0.09,0.3,0.38) | bevel(all,0.03,segs=2) | {M("helm",c,0.85,0.35)} | move(0.48,-0.22,0.02)
pipi_kiri = _pipi | mirror(x)
hidung = box(0.09,0.32,0.06) | {GOLD} | move(0,-0.2,0.48)
permata = icosphere(0.07,subdiv=1) | {gem((0.85,0.1,0.15))} | move(0,0.16,0.47)
{h}
'''
def wizard_hat(c=(0.5,0.35,0.85)):
    return f'''
brim = cyl(0.68,0.06,segs=28,axis=y) | scale(1,1,0.94) | {M("topi",c,0.1,0.75)}
kerucut = cone(0.4,0.03,0.95,segs=20) | rot(0.16,0,0.14) | {M("topi",c,0.1,0.75)} | move(0.06,0.48,-0.04)
band = torus(0.4,0.05,segs=24,rings=10) | rot(90,0,0) | scale(1,0.94,1) | {GOLD} | move(0,0.06,0)
permata = icosphere(0.08,subdiv=1) | {gem((1.0,0.82,0.25))} | move(0,0.08,0.42)
pom = sphere(0.09,segs=12) | {M("pom",(1.0,0.85,0.4),0.1,0.8)} | move(0.2,0.92,-0.12)
'''
def crown(c=(0.95,0.72,0.22),gemc=(0.85,0.1,0.15)):
    spikes='\n'.join(f'duri{i} = cone(0.07,0.01,0.3,segs=8) | {GOLD} | move({0.46*__import__("math").cos(i*1.047):.3f},0.3,{0.43*__import__("math").sin(i*1.047):.3f})' for i in range(6))
    return f'''
band = cyl(0.48,0.2,segs=24,axis=y) | scale(1,1,0.94) | {M("mahkota",c,0.95,0.28)}
{spikes}
permata = icosphere(0.1,subdiv=1) | scale(0.8,1.4,0.8) | {gem(gemc)} | move(0,0.02,0.47)
'''
def hood(c=(0.32,0.25,0.5)):
    return f'''
tudung = cone(0.52,0.06,0.85,segs=20) | rot(0.2,0,0) | {M("tudung",c,0.05,0.85)} | move(0,0.28,-0.06)
trim = torus(0.42,0.045,segs=24,rings=10) | rot(1.25,0,0) | {GOLD} | move(0,-0.02,0.08)
_flap = box(0.15,0.5,0.05) | bevel(all,0.02,segs=2) | {M("tudung",c,0.05,0.85)} | rot(0.1,0,0.15) | move(0.34,-0.42,0.26)
flap_kiri = _flap | mirror(x)
permata = icosphere(0.06,subdiv=1) | {gem((0.65,0.4,0.95))} | move(0,0.34,0.34)
'''
def wings(kind='dragon'):
    if kind=='cape':
        return f'''
seg0 = box(0.66,0.4,0.05) | bevel(all,0.02,segs=2) | {M("cape",(0.45,0.2,0.55),0.05,0.85)} | rot(0.12,0,0) | move(0,-0.2,-0.03)
seg1 = box(0.74,0.4,0.05) | bevel(all,0.02,segs=2) | {M("cape",(0.5,0.24,0.6),0.05,0.85)} | rot(0.22,0,0) | move(0,-0.56,-0.1)
seg2 = box(0.82,0.4,0.05) | bevel(all,0.02,segs=2) | {M("cape",(0.55,0.28,0.65),0.05,0.85)} | rot(0.32,0,0) | move(0,-0.92,-0.2)
clasp = icosphere(0.09,subdiv=1) | {gem((1.0,0.82,0.25))} | move(0,0.02,0.05)
hem = box(0.84,0.07,0.055) | {GOLD} | rot(0.32,0,0) | move(0,-1.1,-0.26)
'''
    if kind=='angel':
        feathers=''
        for i in range(5):
            feathers+=f'_bulu{i} = cone({0.20-i*0.02:.2f},0.02,{1.3-i*0.14:.2f},segs=8) | scale(1,1,0.3) | {M("bulu",(0.98,0.97,0.94),0.05,0.7)} | rot(0,0,{-1.15+i*0.2:.2f}) | move({0.42+i*0.3:.2f},{0.55-i*0.26:.2f},-0.06)\nbulu_kiri{i} = _bulu{i} | mirror(x)\n'
        return feathers+f'''
mount = box(0.34,0.3,0.12) | bevel(all,0.04,segs=2) | {GOLD} | move(0,0.1,0)
permata = icosphere(0.09,subdiv=1) | {gem((1.0,0.82,0.25))} | move(0,0.35,0.08)
'''
    # dragon / crystal membrane
    mem=(0.55,0.15,0.13) if kind=='dragon' else (0.75,0.55,0.95)
    return f'''
_sayap = extrude2d([(0.05,0.1),(0.45,0.55),(0.95,0.85),(1.45,0.95),(1.65,0.78),(1.35,0.45),(1.15,0.55),(0.9,0.2),(0.65,0.32),(0.4,0.0),(0.05,-0.15)],-0.03,0.03)
 | bevel(all,0.02,segs=2) | {M("membran",mem,0.2,0.5,(tuple(x*0.25 for x in mem)))}
sayap_kiri = _sayap | mirror(x)
_tulang = tube(bezier([(0.06,0.05,0.04),(0.6,0.62,0.04),(1.25,0.92,0.04),(1.62,0.76,0.04)],segs=28),r=0.045) | {GOLD}
tulang_kiri = _tulang | mirror(x)
_jari = tube(bezier([(0.06,-0.02,0.04),(0.55,0.3,0.04),(1.05,0.5,0.04),(1.32,0.44,0.04)],segs=24),r=0.03) | {GOLD}
jari_kiri = _jari | mirror(x)
mount = box(0.34,0.34,0.14) | bevel(all,0.05,segs=2) | {GOLD}
permata = icosphere(0.1,subdiv=1) | {gem((0.85,0.1,0.15))} | move(0,0.05,0.1)
'''
def pendant(c=(0.2,0.8,0.55)):
    return f'''
rantai = torus(0.3,0.018,segs=28,rings=8) | rot(0.5,0,0) | {GOLD} | move(0,0.22,0)
permata = icosphere(0.13,subdiv=1) | scale(1,1.45,0.7) | {gem(c)} | move(0,-0.12,0.1)
bingkai = torus(0.14,0.025,segs=24,rings=8) | scale(1,1.4,1) | {GOLD} | move(0,-0.12,0.1)
'''
def ring(c=(0.85,0.1,0.15)):
    return f'''
band = torus(0.2,0.045,segs=28,rings=12) | {GOLD}
permata = icosphere(0.1,subdiv=1) | scale(1,1.3,1) | {gem(c)} | move(0,0.26,0)
_cakar = cone(0.03,0.005,0.14,segs=8) | {GOLD} | rot(0,0,-0.5) | move(0.09,0.2,0)
cakar_kiri = _cakar | mirror(x)
'''
def boots(c=(0.45,0.27,0.15)):
    one=f'''
_shaft = cyl(0.16,0.36,segs=16,axis=y) | {M("sepatu",c,0.2,0.7)} | move(0.24,0.3,0)
cuff_kanan = cyl(0.185,0.1,segs=16,axis=y) | {GOLD} | move(0.24,0.48,0)
kaki_kanan = box(0.26,0.16,0.52) | bevel(all,0.05,segs=2) | {M("sepatu",c,0.2,0.7)} | move(0.24,0.1,0.1)
sol_kanan = box(0.28,0.07,0.56) | bevel(all,0.03,segs=2) | {DARK} | move(0.24,0.035,0.1)
ujung_kanan = cone(0.11,0.02,0.26,segs=10) | rot(1.57,0,0) | {GOLD} | move(0.24,0.1,0.44)
'''
    return one+'''
shaft_kiri = _shaft | mirror(x)
cuff_kiri = cuff_kanan | mirror(x)
kaki_kiri = kaki_kanan | mirror(x)
sol_kiri = sol_kanan | mirror(x)
ujung_kiri = ujung_kanan | mirror(x)
'''
def pants(c=(0.35,0.45,0.75),skirt=False):
    if skirt:
        return f'''
pinggang = cyl(0.44,0.18,segs=20,axis=y) | scale(1,1,0.9) | {M("rok",c,0.1,0.8)} | move(0,0.62,0)
sabuk = cyl(0.46,0.1,segs=20,axis=y) | scale(1,1,0.9) | {DARK} | move(0,0.74,0)
rok0 = cone(0.5,0.44,0.2,segs=20) | scale(1,1,0.9) | {M("rok",c,0.1,0.8)} | move(0,0.44,0)
rok1 = cone(0.56,0.5,0.2,segs=20) | scale(1,1,0.9) | {GOLD} | move(0,0.26,0)
_kaki = cyl(0.15,0.44,segs=14,axis=y) | {DARK} | move(0.22,-0.05,0)
kaki_kiri = _kaki | mirror(x)
gesper = box(0.17,0.13,0.07) | {GOLD} | move(0,0.74,0.42)
'''
    return f'''
pinggang = cyl(0.44,0.2,segs=20,axis=y) | scale(1,1,0.9) | {M("celana",c,0.1,0.8)} | move(0,0.62,0)
sabuk = cyl(0.46,0.1,segs=20,axis=y) | scale(1,1,0.9) | {DARK} | move(0,0.74,0)
_kaki = cyl(0.19,0.62,segs=16,axis=y) | {M("celana",c,0.1,0.8)} | move(0.22,0.22,0)
kaki_kiri = _kaki | mirror(x)
_manset = cyl(0.175,0.12,segs=16,axis=y) | {GOLD} | move(0.22,-0.06,0)
manset_kiri = _manset | mirror(x)
gesper = box(0.17,0.13,0.07) | {GOLD} | move(0,0.74,0.42)
'''
def tshirt(c=(0.55,0.7,0.9)):
    return f'''
badan = box(0.78,0.85,0.46) | bevel(all,0.09,segs=3) | {M("baju",c,0.3,0.65)} | move(0,0.45,0)
kerah = torus(0.3,0.055,segs=24,rings=10) | rot(90,0,0) | scale(1,0.9,1) | {GOLD} | move(0,0.9,0)
_lengan = cyl(0.18,0.34,segs=14,axis=y) | {M("baju",c,0.3,0.65)} | rot(0,0,0.5) | move(0.5,0.72,0)
lengan_kiri = _lengan | mirror(x)
hem = cyl(0.45,0.1,segs=20,axis=y) | scale(1,1,0.72) | {GOLD} | move(0,0.04,0)
permata = icosphere(0.07,subdiv=1) | {gem((0.85,0.1,0.15))} | move(0,0.68,0.26)
'''
# ---------- props ----------
def warp_gate():
    return f'''
_pilar = box(0.5,3.4,0.5) | bevel(all,0.08,segs=2) | {M("batu",(0.85,0.8,0.9),0.1,0.7)} | move(1.5,1.7,0)
pilar_kiri = _pilar | mirror(x)
cincin = torus(1.55,0.16,segs=40,rings=12) | {M("portal",(0.65,0.45,0.95),0.4,0.3,(0.3,0.15,0.5))} | move(0,2.1,0)
inti = cyl(1.38,0.06,segs=36,axis=z) | {M("inti",(0.75,0.9,1.0),0.1,0.2,(0.35,0.5,0.7))} | move(0,2.1,-0.05)
permata = icosphere(0.24,subdiv=1) | {gem((1.0,0.55,0.75))} | move(0,3.95,0)
alas = box(3.8,0.3,1.2) | bevel(all,0.08,segs=2) | {M("batu",(0.8,0.75,0.85),0.1,0.7)} | move(0,0.15,0)
'''
def fountain():
    return f'''
kolam = cyl(1.5,0.5,segs=28,axis=y) | {M("batu",(0.85,0.88,0.92),0.1,0.65)} | move(0,0.25,0)
air = cyl(1.32,0.1,segs=28,axis=y) | {M("air",(0.45,0.8,0.98),0.1,0.15,(0.1,0.3,0.45))} | move(0,0.5,0)
tiang = cyl(0.22,1.3,segs=16,axis=y) | {M("batu",(0.85,0.88,0.92),0.1,0.65)} | move(0,1.0,0)
mangkuk = cyl(0.75,0.22,segs=24,axis=y) | {M("batu",(0.9,0.85,0.95),0.1,0.65)} | move(0,1.72,0)
permata = icosphere(0.2,subdiv=1) | scale(1,1.5,1) | {gem((0.45,0.85,0.98))} | move(0,2.15,0)
'''
def chest():
    return f'''
kotak = box(1.1,0.62,0.72) | bevel(all,0.05,segs=2) | {WOOD} | move(0,0.31,0)
tutup = cyl(0.37,1.1,segs=18,axis=x) | scale(1,0.75,1) | {M("kayu2",(0.62,0.42,0.24),0,0.85)} | move(0,0.62,0)
_band = box(0.1,0.72,0.76) | {GOLD} | move(0.38,0.36,0)
band_kiri = _band | mirror(x)
kunci = box(0.2,0.26,0.08) | bevel(all,0.03,segs=2) | {GOLD} | move(0,0.52,0.39)
permata = icosphere(0.07,subdiv=1) | {gem((0.85,0.1,0.15))} | move(0,0.52,0.45)
'''
def potion(c=(0.95,0.3,0.4)):
    return f'''
botol = sphere(0.3,segs=20) | scale(1,1.1,1) | {M("kaca",c,0.1,0.15,tuple(x*0.4 for x in c))} | move(0,0.32,0)
leher = cyl(0.1,0.3,segs=14,axis=y) | {M("kaca",c,0.1,0.15)} | move(0,0.72,0)
gabus = cyl(0.11,0.14,segs=14,axis=y) | {M("gabus",(0.8,0.65,0.42),0,0.9)} | move(0,0.92,0)
label = box(0.3,0.24,0.03) | {M("label",(0.97,0.93,0.82),0,0.9)} | move(0,0.32,0.29)
'''
def big_gem(c=(0.55,0.85,0.98)):
    return f'''
permata = icosphere(0.42,subdiv=1) | scale(1,1.55,1) | {gem(c)} | move(0,0.62,0)
cincin = torus(0.5,0.045,segs=28,rings=10) | rot(1.1,0,0.3) | {GOLD} | move(0,0.62,0)
alas = cyl(0.4,0.14,segs=20,axis=y) | {M("batu",(0.85,0.8,0.9),0.1,0.7)} | move(0,0.07,0)
'''
def chair():
    return f'''
dudukan = box(0.62,0.09,0.58) | bevel(all,0.03,segs=2) | {WOOD} | move(0,0.5,0)
sandaran = box(0.62,0.78,0.08) | bevel(all,0.03,segs=2) | {WOOD} | move(0,0.95,-0.26)
_kaki = cyl(0.04,0.5,segs=10,axis=y) | {DARK} | move(0.26,0.25,0.24)
kaki2 = _kaki | mirror(x)
_kaki3 = cyl(0.04,0.5,segs=10,axis=y) | {DARK} | move(0.26,0.25,-0.24)
kaki4 = _kaki3 | mirror(x)
bantal = box(0.54,0.09,0.5) | bevel(all,0.04,segs=2) | {M("bantal",(1.0,0.62,0.72),0,0.9)} | move(0,0.58,0)
'''
def table():
    return f'''
atas = cyl(0.85,0.09,segs=28,axis=y) | {WOOD} | move(0,0.92,0)
tiang = cyl(0.09,0.85,segs=12,axis=y) | {DARK} | move(0,0.46,0)
alas = cyl(0.45,0.08,segs=20,axis=y) | {DARK} | move(0,0.04,0)
taplak = cyl(0.6,0.04,segs=24,axis=y) | {M("taplak",(1.0,0.85,0.9),0,0.9)} | move(0,0.98,0)
vas = cyl(0.11,0.26,segs=14,axis=y) | {M("vas",(0.55,0.8,0.95),0.2,0.4)} | move(0,1.13,0)
bunga = sphere(0.16,segs=14) | {M("bunga",(1.0,0.55,0.72),0,0.8)} | move(0,1.38,0)
'''
def bed():
    return f'''
rangka = box(1.3,0.32,2.3) | bevel(all,0.05,segs=2) | {WOOD} | move(0,0.3,0)
kasur = box(1.2,0.24,2.2) | bevel(all,0.08,segs=3) | {M("kasur",(0.97,0.95,0.92),0,0.95)} | move(0,0.56,0)
selimut = box(1.24,0.14,1.35) | bevel(all,0.06,segs=2) | {M("selimut",(0.62,0.78,0.98),0,0.95)} | move(0,0.68,0.38)
bantal = box(0.8,0.16,0.45) | bevel(all,0.07,segs=3) | {M("bantal",(1.0,0.85,0.9),0,0.95)} | move(0,0.72,-0.82)
kepala = box(1.3,1.0,0.1) | bevel(all,0.04,segs=2) | {WOOD} | move(0,0.8,-1.16)
'''
def saddle():
    return f'''
dudukan = box(0.72,0.2,0.95) | bevel(all,0.09,segs=3) | {LEATHER} | move(0,0.42,0)
sandaran = box(0.72,0.5,0.14) | bevel(all,0.06,segs=2) | {LEATHER} | rot(-0.25,0,0) | move(0,0.62,-0.46)
pommel = sphere(0.11,segs=14) | {GOLD} | move(0,0.62,0.48)
_sayap = box(0.08,0.5,0.8) | bevel(all,0.04,segs=2) | {M("kulit2",(0.55,0.34,0.2),0,0.9)} | rot(0,0,0.18) | move(0.4,0.2,0)
sayap_kiri = _sayap | mirror(x)
permata = icosphere(0.07,subdiv=1) | {gem((0.85,0.1,0.15))} | move(0,0.72,0.5)
'''
def sakura():
    return f'''
batang = cyl(0.26,2.6,segs=14,axis=y) | {M("batang",(0.5,0.36,0.3),0,0.9)} | move(0,1.3,0)
_cabang = cyl(0.1,1.7,segs=10,axis=y) | {M("batang",(0.5,0.36,0.3),0,0.9)} | rot(0,0,-0.7) | move(0.65,2.9,0)
cabang_kiri = _cabang | mirror(x)
kanopi = sphere(1.8,segs=20) | scale(1,0.85,1) | {M("sakura",(1.0,0.7,0.82),0,0.9)} | move(0,4.2,0)
_kanopi2 = sphere(1.25,segs=16) | {M("sakura2",(1.0,0.8,0.88),0,0.9)} | move(1.3,3.6,0.4)
kanopi_kiri = _kanopi2 | mirror(x)
puncak = sphere(1.0,segs=16) | {M("sakura3",(1.0,0.86,0.92),0,0.9)} | move(0.2,5.4,0)
'''
def mushroom(cap=(0.95,0.35,0.5)):
    return f'''
batang = cyl(0.42,1.7,segs=16,axis=y) | {M("batang",(0.98,0.93,0.85),0,0.9)} | move(0,0.85,0)
tudung = sphere(1.35,segs=22) | scale(1,0.55,1) | {M("tudung",cap,0.05,0.75)} | move(0,1.95,0)
_bintik = sphere(0.2,segs=10) | scale(1,0.45,1) | {M("bintik",(1,1,1),0,0.9)} | move(0.85,2.42,0)
bintik_kiri = _bintik | mirror(x)
bintik_atas = sphere(0.26,segs=10) | scale(1,0.45,1) | {M("bintik",(1,1,1),0,0.9)} | move(0,2.72,0)
pintu = box(0.42,0.7,0.08) | bevel(all,0.04,segs=2) | {WOOD} | move(0,0.42,0.42)
'''
def lantern():
    return f'''
tiang = cyl(0.07,2.6,segs=12,axis=y) | {DARK} | move(0,1.3,0)
alas = cyl(0.3,0.18,segs=16,axis=y) | {M("batu",(0.8,0.78,0.85),0.1,0.7)} | move(0,0.09,0)
kotak = box(0.52,0.62,0.52) | bevel(all,0.04,segs=2) | {M("lampu",(1.0,0.82,0.45),0.1,0.4,(0.7,0.45,0.12))} | move(0,2.85,0)
atap = cone(0.55,0.05,0.4,segs=4) | rot(0,0.785,0) | {M("atap",(0.85,0.35,0.4),0.1,0.7)} | move(0,3.36,0)
permata = icosphere(0.09,subdiv=1) | {gem((1.0,0.82,0.25))} | move(0,3.62,0)
'''
def quest_board():
    return f'''
_papan = box(1.7,1.15,0.09) | bevel(all,0.04,segs=2) | {WOOD} | move(0,1.55,0)
atap = box(1.95,0.09,0.55) | bevel(all,0.03,segs=2) | {M("atap",(0.85,0.4,0.45),0.1,0.75)} | rot(0.35,0,0) | move(0,2.28,0.08)
_tiang = cyl(0.07,2.1,segs=10,axis=y) | {DARK} | move(0.72,1.05,-0.05)
tiang_kiri = _tiang | mirror(x)
kertas = box(0.42,0.55,0.03) | {M("kertas",(0.97,0.93,0.82),0,0.9)} | rot(0,0,0.06) | move(-0.45,1.6,0.07)
kertas2 = box(0.42,0.55,0.03) | {M("kertas",(0.97,0.9,0.78),0,0.9)} | rot(0,0,-0.05) | move(0.15,1.52,0.07)
kertas3 = box(0.36,0.46,0.03) | {M("kertas",(0.95,0.88,0.75),0,0.9)} | move(0.62,1.68,0.07)
'''
def barrel():
    return f'''
badan = cyl(0.42,0.95,segs=20,axis=y) | scale(1.12,1,1.12) | {WOOD} | move(0,0.48,0)
band0 = torus(0.48,0.035,segs=24,rings=8) | rot(90,0,0) | {DARK} | move(0,0.78,0)
band1 = torus(0.5,0.035,segs=24,rings=8) | rot(90,0,0) | {DARK} | move(0,0.48,0)
band2 = torus(0.48,0.035,segs=24,rings=8) | rot(90,0,0) | {DARK} | move(0,0.18,0)
tutup = cyl(0.4,0.06,segs=20,axis=y) | {M("kayu2",(0.62,0.42,0.24),0,0.85)} | move(0,0.98,0)
'''
def crate():
    return f'''
kotak = box(0.85,0.85,0.85) | bevel(all,0.04,segs=2) | {WOOD} | move(0,0.43,0)
_silang = box(1.05,0.13,0.05) | {DARK} | rot(0,0,0.785) | move(0,0.43,0.44)
silang2 = box(1.05,0.13,0.05) | {DARK} | rot(0,0,-0.785) | move(0,0.43,0.44)
bingkai = box(0.92,0.12,0.92) | {DARK} | move(0,0.88,0)
'''
def crystal_cluster(c=(0.65,0.5,0.98)):
    return f'''
utama = icosphere(0.34,subdiv=1) | scale(1,2.1,1) | {gem(c)} | move(0,0.66,0)
_samping = icosphere(0.22,subdiv=1) | scale(1,1.9,1) | {gem(c)} | rot(0,0,-0.45) | move(0.42,0.42,0.1)
samping_kiri = _samping | mirror(x)
alas = cyl(0.55,0.22,segs=18,axis=y) | {M("batu",(0.72,0.68,0.82),0.1,0.8)} | move(0,0.11,0)
'''
def banner():
    return f'''
tiang = cyl(0.06,3.2,segs=12,axis=y) | {DARK} | move(0,1.6,0)
palang = cyl(0.045,1.1,segs=10,axis=x) | {GOLD} | move(0,3.05,0)
kain = box(0.92,1.5,0.05) | bevel(all,0.03,segs=2) | {M("kain",(0.9,0.35,0.5),0.05,0.85)} | move(0,2.25,0)
ujung = cone(0.46,0.02,0.5,segs=4) | scale(1,1,0.12) | rot(3.14,0.785,0) | {M("kain",(0.9,0.35,0.5),0.05,0.85)} | move(0,1.28,0)
permata = icosphere(0.13,subdiv=1) | {gem((1.0,0.82,0.25))} | move(0,2.45,0.06)
bola = sphere(0.1,segs=12) | {GOLD} | move(0,3.3,0)
'''
def lamp_post(): return lantern()
def bookshelf():
    rows=''
    cols=[(0.9,0.4,0.45),(0.4,0.65,0.95),(0.5,0.85,0.55),(0.95,0.75,0.35),(0.7,0.5,0.95)]
    for r in range(3):
        for i in range(5):
            rows+=f'buku{r}_{i} = box(0.13,0.42,0.3) | {M(f"buku{r}{i}",cols[(r+i)%5],0.05,0.8)} | move({-0.52+i*0.26:.2f},{0.45+r*0.62:.2f},0.02)\n'
    return f'''
rangka = box(1.5,2.0,0.42) | bevel(all,0.04,segs=2) | {WOOD} | move(0,1.0,-0.08)
{rows}
_rak = box(1.34,0.06,0.38) | {DARK} | move(0,0.76,0.02)
rak2 = box(1.34,0.06,0.38) | {DARK} | move(0,1.38,0.02)
'''

ITEMS=[
 # slug, label, slot/cat, recipe
 ('pedang-besi','Pedang Besi','WeaponR',sword()),
 ('pedang-naga','Pedang Naga (sayap melengkung)','WeaponR',sword((0.82,0.86,0.92),wing=True)),
 ('pedang-api','Pedang Api','WeaponR',sword((0.98,0.55,0.2),flame=True)),
 ('pedang-es','Pedang Es','WeaponR',sword((0.72,0.92,1.0))),
 ('kapak-perang','Kapak Perang','WeaponR',axe()),
 ('kapak-naga','Kapak Naga','WeaponR',axe((0.45,0.85,0.55))),
 ('tongkat-kristal','Tongkat Kristal','WeaponR',staff('crystal')),
 ('tongkat-tengkorak','Tongkat Tengkorak','WeaponR',staff('skull',(0.9,0.2,0.15))),
 ('tongkat-bintang','Tongkat Bintang','WeaponR',staff('star')),
 ('busur-kayu','Busur Kayu','WeaponR',bow()),
 ('busur-naga','Busur Naga','WeaponR',bow((0.4,0.75,0.45),(0.3,0.9,0.45))),
 ('tombak-besi','Tombak Besi','WeaponR',spear()),
 ('trisula','Trisula','WeaponR',spear(True,(0.55,0.85,0.98))),
 ('belati-bayangan','Belati Bayangan','WeaponL',dagger()),
 ('perisai-besi','Perisai Besi','WeaponL',shield()),
 ('perisai-naga','Perisai Naga','WeaponL',shield((0.45,0.8,0.55),(0.85,0.1,0.15),True)),
 ('perisai-suci','Perisai Suci','WeaponL',shield((0.97,0.9,0.7),(1.0,0.82,0.25))),
 ('buku-sihir','Buku Sihir Kristal','WeaponL',book()),
 ('orb-aether','Orb Kiri Aether','WeaponL',orb()),
 ('helm-besi','Helm Besi','Hat',helm()),
 ('helm-naga','Helm Naga','Hat',helm((0.45,0.8,0.55),True)),
 ('helm-api','Helm Api','Hat',helm((0.95,0.5,0.25),True)),
 ('topi-penyihir','Topi Penyihir','Hat',wizard_hat()),
 ('mahkota-suci','Mahkota Suci','Hat',crown()),
 ('mahkota-naga','Mahkota Naga','Hat',crown((0.5,0.85,0.55),(0.3,0.9,0.45))),
 ('tudung-bayangan','Tudung Bayangan','Hat',hood()),
 ('diadem-kristal','Diadem Kristal','Hat',crown((0.8,0.85,0.95),(0.75,0.55,0.98))),
 ('sayap-naga','Sayap Naga melengkung','Wings',wings('dragon')),
 ('sayap-suci','Sayap Suci malaikat','Wings',wings('angel')),
 ('sayap-kristal','Sayap Kristal','Wings',wings('crystal')),
 ('cape-penyihir','Cape Penyihir','Wings',wings('cape')),
 ('liontin-giok','Liontin Giok','Acc',pendant()),
 ('amulet-petir','Amulet Petir','Acc',pendant((1.0,0.85,0.25))),
 ('cincin-naga','Cincin Naga','Acc',ring((0.3,0.9,0.45))),
 ('cincin-kristal','Cincin Kristal','Acc',ring((0.75,0.55,0.98))),
 ('sepatu-bot-kulit','Sepatu Bot Kulit','Shoes',boots()),
 ('sepatu-plat-baja','Sepatu Plat Baja','Shoes',boots((0.7,0.75,0.85))),
 ('celana-kulit','Celana Kulit','Bottom',pants((0.5,0.38,0.3))),
 ('rok-penyihir','Rok Penyihir','Bottom',pants((0.62,0.45,0.9),True)),
 ('zirah-plat-baja','Zirah Plat Baja (Tshirt)','Tshirt',tshirt((0.72,0.8,0.9))),
 ('jubah-penyihir','Jubah Penyihir (Tshirt)','Tshirt',tshirt((0.6,0.45,0.9))),
 # props
 ('gerbang-warp','Gerbang Warp','Props',warp_gate()),
 ('air-mancur','Air Mancur Plaza','Props',fountain()),
 ('peti-harta','Peti Harta','Props',chest()),
 ('potion-merah','Potion Merah','Props',potion()),
 ('potion-biru','Potion Biru','Props',potion((0.3,0.55,0.98))),
 ('permata-gacha','Permata Gacha','Props',big_gem()),
 ('kursi-housing','Kursi Housing','Props',chair()),
 ('meja-housing','Meja Housing','Props',table()),
 ('tempat-tidur','Tempat Tidur Housing','Props',bed()),
 ('rak-buku','Rak Buku Housing','Props',bookshelf()),
 ('sadel-mount','Sadel Mount','Props',saddle()),
 ('pohon-sakura','Pohon Sakura','Props',sakura()),
 ('jamur-raksasa','Jamur Raksasa','Props',mushroom()),
 ('lentera-desa','Lentera Desa','Props',lantern()),
 ('papan-quest','Papan Quest','Props',quest_board()),
 ('tong-kayu','Tong Kayu','Props',barrel()),
 ('peti-kayu','Peti Kayu','Props',crate()),
 ('kluster-kristal','Kluster Kristal Aether','Props',crystal_cluster()),
 ('bendera-guild','Bendera Guild','Props',banner()),
]

def main():
    only=sys.argv[1:] or None
    manifest=[]; fails=[]
    for slug,label,cat,recipe in ITEMS:
        if only and slug not in only: continue
        rp=os.path.join(REC,slug+'.sculta')
        open(rp,'w').write(f"# {label} [{cat}] — Sculta parametrik Arcadia RPG v35\n"+recipe)
        out=os.path.join(GLB,slug+'.glb'); png=os.path.join(PREV,slug+'.png')
        r=subprocess.run(['node',SCULTA,'eval','--strict','--scene','--out',out,'--render',png,'--size','384',rp],
                         capture_output=True,text=True,timeout=120)
        ok=r.returncode==0 and os.path.exists(out)
        wt='WT=ok' in (r.stdout+r.stderr) or ok
        size=os.path.getsize(out) if os.path.exists(out) else 0
        print(('OK ' if ok else 'FAIL ')+slug,size)
        if not ok:
            fails.append(slug); print((r.stdout+r.stderr)[-800:])
        manifest.append({'slug':slug,'label':label,'category':cat,'glb':f'models/sculta/{slug}.glb',
                         'recipe':f'sculta-recipes/{slug}.sculta','bytes':size,'watertight_strict':bool(ok)})
    if not only:
        json.dump({'version':'35.0','count':len(manifest),'items':manifest},
                  open(os.path.join(GLB,'manifest.json'),'w'),indent=1,ensure_ascii=False)
    print('TOTAL',len(manifest),'FAIL',fails,'BYTES',sum(m['bytes'] for m in manifest))
    return 1 if fails else 0
if __name__=='__main__': sys.exit(main())
