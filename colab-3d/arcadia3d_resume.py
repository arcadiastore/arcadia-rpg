#!/usr/bin/env python3
"""Arcadia3D checkpoint-resume (versi script dari notebook
Arcadia-Text3D-Colab-T4.ipynb — isi sama, satu karakter per run).
Di Colab: upload file ini lalu jalankan  %run arcadia3d_resume.py
Checkpoint per tahap di Google Drive MyDrive/Arcadia3D/<NAMA>/;
tahap yang sudah jadi dilewati saat dijalankan ulang.
"""



# ======================================================================# ====== UBAH DI SINI ======
NAMA = 'cowok'           # 'cowok' atau 'cewek' — SATU karakter per run
MODE = 'foto'            # 'foto' atau 'teks'
PROMPT = {
    'cowok': 'cute chibi anime boy, spiky red hair, purple vest, beige shorts, big brown boots, A-pose',
    'cewek': 'cute chibi anime girl, short brown hair, purple top, white skirt, brown boots, A-pose',
}
SEED = 1234
STEPS = 5                # mini-Turbo cukup 5 step
GUIDANCE = 5.0
OCTREE = 192             # 192 ringan RAM/VRAM T4; naikkan ke 256 bila stabil
MULAI_ULANG_DARI = ''    # '' = resume; atau 'foto'/'rembg'/'shape'/'texture'
PAKAI_CACHE_DRIVE = False # JANGAN cache HF di Drive (lambat/bermasalah di run 20 Des 2026); checkpoint tetap di Drive
# ===========================

assert NAMA in ('cowok', 'cewek'), "NAMA harus 'cowok' atau 'cewek'"
assert MODE in ('foto', 'teks')
assert MULAI_ULANG_DARI in ('', 'foto', 'rembg', 'shape', 'texture')
print(f'Karakter: {NAMA} | Mode: {MODE} | Mulai ulang dari: {MULAI_ULANG_DARI or "- (resume)"}')

import hashlib, json, os, time
from datetime import datetime, timezone

# --- Mount Google Drive (checkpoint harus selamat dari runtime putus) ---
try:
    from google.colab import drive
    drive.mount('/content/drive')
    BASIS = '/content/drive/MyDrive/Arcadia3D'
except Exception as e:
    print('⚠️ Drive tidak ter-mount:', repr(e))
    print('   Checkpoint jatuh ke /content (HILANG saat runtime putus).')
    BASIS = '/content/Arcadia3D'

FOLDER = os.path.join(BASIS, NAMA)
os.makedirs(FOLDER, exist_ok=True)

if PAKAI_CACHE_DRIVE:
    # Model Hugging Face disimpan di Drive: runtime baru tidak unduh ulang.
    os.environ.setdefault('HF_HOME', os.path.join(BASIS, '_cache', 'huggingface'))
    os.makedirs(os.environ['HF_HOME'], exist_ok=True)

TAHAP = {  # urutan pengerjaan -> nama file checkpoint
    'foto':    '01-foto.png',
    'rembg':   '02-rembg.png',
    'shape':   '03-shape.glb',
    'texture': '04-textured.glb',
}
URUTAN = list(TAHAP)
PATH = {t: os.path.join(FOLDER, f) for t, f in TAHAP.items()}
STATE_PATH = os.path.join(FOLDER, 'state.json')

def _sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blok in iter(lambda: f.read(1 << 20), b''):
            h.update(blok)
    return h.hexdigest()

def file_valid(path):
    """File dianggap selesai hanya bila ukuran masuk akal + magic bytes benar.
    Menolak file kosong/setengah tertulis dari run yang terputus."""
    try:
        if os.path.getsize(path) < 10_000:
            return False
        with open(path, 'rb') as f:
            kepala = f.read(8)
        if path.endswith('.png'):
            return kepala.startswith(b'\x89PNG\r\n\x1a\n')
        if path.endswith('.glb'):
            return kepala.startswith(b'glTF')
        return True
    except OSError:
        return False

def baca_state():
    try:
        with open(STATE_PATH) as f:
            return json.load(f)
    except Exception:
        return {'nama': NAMA, 'tahap': {}}

def tulis_state(state):
    state['nama'] = NAMA
    state['diperbarui'] = datetime.now(timezone.utc).isoformat()
    tmp = STATE_PATH + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, STATE_PATH)          # atomik: state tidak pernah setengah

STATE = baca_state()

def catat_tahap(tahap):
    """Tandai tahap selesai di state.json (setelah file final terverifikasi)."""
    p = PATH[tahap]
    STATE.setdefault('tahap', {})[tahap] = {
        'file': TAHAP[tahap],
        'bytes': os.path.getsize(p),
        'sha256': _sha256(p),
        'selesai_pada': datetime.now(timezone.utc).isoformat(),
        'params': {'seed': SEED, 'steps': STEPS, 'octree': OCTREE, 'mode': MODE},
    }
    tulis_state(STATE)
    print(f'💾 Checkpoint tersimpan: {TAHAP[tahap]} '
          f'({os.path.getsize(p)/1e6:.2f} MB) -> {FOLDER}')

def tahap_selesai(tahap):
    """True bila checkpoint tahap ini ada & valid di Drive (boleh dilewati).
    File valid tanpa catatan state (mis. putus tepat sebelum state ditulis,
    atau file diganti manual) diadopsi dan dicatat ulang."""
    p = PATH[tahap]
    if not file_valid(p):
        return False
    catatan = STATE.get('tahap', {}).get(tahap)
    if not catatan or catatan.get('bytes') != os.path.getsize(p):
        catat_tahap(tahap)
    return True

def path_tmp(tahap):
    akar, ext = os.path.splitext(PATH[tahap])
    return akar + '.tmp' + ext           # ekstensi asli dipertahankan (exporter butuh)

def finalisasi(tahap, tmp):
    """Pindahkan file sementara -> file checkpoint final secara atomik, lalu catat."""
    assert file_valid(tmp), f'Hasil tahap {tahap} tidak valid: {tmp}'
    os.replace(tmp, PATH[tahap])
    catat_tahap(tahap)

# --- Minta ulang dari tahap tertentu: backup, jangan hapus ---
if MULAI_ULANG_DARI:
    cap = time.strftime('%Y%m%d-%H%M%S')
    for t in URUTAN[URUTAN.index(MULAI_ULANG_DARI):]:
        if os.path.exists(PATH[t]):
            os.replace(PATH[t], PATH[t] + f'.bak-{cap}')
            print(f'↩️  {TAHAP[t]} di-backup (.bak-{cap}), akan dibuat ulang.')
        STATE.get('tahap', {}).pop(t, None)
    tulis_state(STATE)

SELESAI = {t: tahap_selesai(t) for t in URUTAN}
print(f'\n📂 Folder checkpoint: {FOLDER}')
for t in URUTAN:
    print(f'  {"✅" if SELESAI[t] else "⬜"} {t:8s} {TAHAP[t]}')
sisa = [t for t in URUTAN if not SELESAI[t]]
print('▶️  Run ini mengerjakan:', sisa if sisa else 'tidak ada — semua tahap sudah jadi!')

if tahap_selesai('foto'):
    print('⏭️  01-foto.png sudah ada di Drive, upload dilewati.')
elif MODE == 'foto':
    from google.colab import files
    print(f'Unggah foto referensi karakter {NAMA} (satu file gambar)…')
    up = files.upload()
    assert up, 'Tidak ada file terunggah. Run sel ini lagi dan pilih foto.'
    nama_file, data = next(iter(up.items()))
    tmp = path_tmp('foto')
    with open(tmp, 'wb') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    # Normalisasi ke PNG agar tahap berikutnya selalu membaca format sama.
    from PIL import Image
    Image.open(tmp).convert('RGBA').save(tmp, 'PNG')
    finalisasi('foto', tmp)
else:
    print('Mode teks: gambar dibuat setelah install (sel tahap 2).')

import gc, subprocess, sys

PERLU_GPU = not (tahap_selesai('shape') and tahap_selesai('texture'))
if tahap_selesai('texture'):
    print('⏭️  Hasil akhir sudah jadi; cek GPU + install dilewati.')
else:
    print(subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total',
                          '--format=csv,noheader'],
                         capture_output=True, text=True).stdout)
    import torch
    assert torch.cuda.is_available(), \
        'GPU tidak terdeteksi! Runtime -> Change runtime type -> T4 GPU, lalu Run all lagi. Checkpoint aman di Drive.'
    vram = torch.cuda.get_device_properties(0).total_memory / 1e9
    print(f'GPU: {torch.cuda.get_device_name(0)} | VRAM: {vram:.1f} GB')
    assert vram >= 14, f'VRAM {vram:.0f} GB terlalu kecil. Pilih runtime T4 GPU (16 GB).'

    os.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF', 'expandable_segments:True')
    os.environ.setdefault('MAX_JOBS', '2')
    if not os.path.isdir('/content/Hunyuan3D-2'):
        subprocess.run(['git', 'clone', '--depth', '1',
                        'https://github.com/Tencent-Hunyuan/Hunyuan3D-2.git',
                        '/content/Hunyuan3D-2'], check=True)
    if '/content/Hunyuan3D-2' not in sys.path:
        sys.path.insert(0, '/content/Hunyuan3D-2')

    # Pin hanya bila versi terpasang belum cocok (Run All ulang di runtime
    # yang sama tidak install ulang).
    from importlib import metadata
    PIN = {'transformers': '4.46.3', 'diffusers': '0.31.0',
           'huggingface-hub': '0.26.2', 'rembg': '2.0.65'}
    def versi_cocok():
        try:
            return all(metadata.version(k) == v for k, v in PIN.items())
        except metadata.PackageNotFoundError:
            return False
    if versi_cocok():
        print('⏭️  Dependensi terpin sudah terpasang, pip dilewati.')
    else:
        subprocess.run([sys.executable, '-m', 'pip', 'uninstall', '-y', '-q', 'kernels'])
        pkgs = ['transformers==4.46.3', 'diffusers==0.31.0', 'accelerate==1.2.1',
                'huggingface_hub==0.26.2', 'tokenizers==0.20.3', 'safetensors==0.4.5',
                'numpy==2.1.3', 'pillow==11.0.0', 'einops==0.8.0', 'omegaconf==2.3.0',
                'trimesh==4.5.3', 'pygltflib==1.16.2', 'xatlas==0.0.11',
                'pymeshlab==2025.7.post1', 'opencv-python-headless==4.10.0.84',
                'rembg==2.0.65', 'onnxruntime==1.20.1', 'ninja', 'pybind11']
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q'] + pkgs, check=True)
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-e',
                        '/content/Hunyuan3D-2', '--no-deps'], check=True)
        print('⚠️ Bila numpy baru terpasang/berubah: Runtime -> Restart session, lalu Run All lagi. Checkpoint Drive membuat tahap jadi dilewati.')

    # Shim: paket baru mengimpor IncompleteSnapshotError dari hub>=1.x;
    # hub 0.26.2 yang cocok checkpoint belum punya nama itu.
    import huggingface_hub.errors as _hfe
    if not hasattr(_hfe, 'IncompleteSnapshotError'):
        class IncompleteSnapshotError(_hfe.LocalEntryNotFoundError):
            pass
        _hfe.IncompleteSnapshotError = IncompleteSnapshotError

    # Ekstensi CUDA tekstur: bangun hanya bila belum bisa diimpor.
    if not tahap_selesai('texture'):
        try:
            import custom_rasterizer  # noqa: F401
            print('⏭️  custom_rasterizer sudah terbangun.')
        except Exception:
            for sub in ['hy3dgen/texgen/custom_rasterizer',
                        'hy3dgen/texgen/differentiable_renderer']:
                r = subprocess.run([sys.executable, 'setup.py', 'install'],
                                   cwd='/content/Hunyuan3D-2/' + sub,
                                   capture_output=True, text=True)
                print(sub, 'OK' if r.returncode == 0
                      else 'GAGAL:\n' + r.stdout[-1000:] + r.stderr[-1000:])
    print('✅ Siap.')

from PIL import Image
from IPython.display import display

if tahap_selesai('rembg'):
    print('⏭️  02-rembg.png sudah ada di Drive, dilewati.')
else:
    if not tahap_selesai('foto'):
        assert MODE == 'teks', 'Foto belum ada. Jalankan sel tahap 1 (upload) dulu.'
        from hy3dgen.text2image import HunyuanDiTPipeline
        t2i = HunyuanDiTPipeline(
            'Tencent-Hunyuan/HunyuanDiT-v1.1-Diffusers-Distilled', device='cuda')
        tmp = path_tmp('foto')
        t2i(PROMPT[NAMA], seed=SEED).convert('RGBA').save(tmp, 'PNG')
        finalisasi('foto', tmp)
        del t2i; gc.collect()
        import torch; torch.cuda.empty_cache()

    from hy3dgen.rembg import BackgroundRemover
    img = Image.open(PATH['foto']).convert('RGB')
    img.thumbnail((512, 512))            # hemat RAM; model resize sendiri
    hasil = BackgroundRemover()(img).convert('RGBA')
    tmp = path_tmp('rembg')
    hasil.save(tmp, 'PNG')
    finalisasi('rembg', tmp)
    del hasil; gc.collect()

img_ref = Image.open(PATH['rembg']).convert('RGBA')
print('Gambar referensi:', img_ref.size)
display(img_ref.resize((256, int(256 * img_ref.height / img_ref.width))))

import time

if tahap_selesai('shape'):
    print('⏭️  03-shape.glb sudah ada di Drive, generate bentuk dilewati.')
else:
    import torch
    from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
    from hy3dgen.shapegen.pipelines import export_to_trimesh

    t0 = time.time()
    pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
        'tencent/Hunyuan3D-2mini', subfolder='hunyuan3d-dit-v2-mini-turbo',
        use_safetensors=True, device='cuda')
    pipe.enable_flashvdm(mc_algo='mc')
    out = pipe(image=img_ref, num_inference_steps=STEPS,
               guidance_scale=GUIDANCE,
               generator=torch.Generator().manual_seed(SEED),
               octree_resolution=OCTREE, num_chunks=100000,
               output_type='mesh')
    mesh = export_to_trimesh(out)[0]
    tmp = path_tmp('shape')
    mesh.export(tmp)
    print(f'{len(mesh.faces)} faces, {(time.time()-t0)/60:.1f} menit')
    finalisasi('shape', tmp)             # <-- checkpoint sebelum lanjut tekstur
    del pipe, out, mesh; gc.collect(); torch.cuda.empty_cache()
    print('✅ Bentuk tersimpan. VRAM dibebaskan untuk tekstur.')

# Patch error tekstur T4 (20 Des 2026) — idempotent, jalankan sebelum import Paint.
import os, pathlib, shutil

def _patch_file(path, replacements, marker):
    p = pathlib.Path(path)
    if not p.exists():
        print('⚠️ Patch dilewati, file tidak ada:', p)
        return
    s = p.read_text()
    if marker in s:
        print('⏭️  Patch sudah terpasang:', p.name)
        return
    for old, new in replacements:
        if old not in s:
            raise RuntimeError(f'Patch gagal: pola tidak ditemukan di {p}: {old[:80]}...')
        s = s.replace(old, new, 1)
    p.write_text(s + f"\n# {marker}\n")
    print('🩹 Patch terpasang:', p)

if tahap_selesai('texture'):
    print('⏭️  Tekstur sudah jadi, patch tekstur dilewati.')
else:
    # 1) modules.py: float16 + meta device + mmap + assign.
    _patch_file(
        '/content/Hunyuan3D-2/hy3dgen/texgen/hunyuanpaint/unet/modules.py',
        [
            ("torch_dtype = kwargs.pop('torch_dtype', torch.float32)",
             "torch_dtype = kwargs.pop('torch_dtype', torch.float16)"),
            ("        unet = UNet2DConditionModel(**config)\n        unet = UNet2p5DConditionModel(unet)\n        unet_ckpt = torch.load(unet_ckpt_path, map_location='cpu', weights_only=True)\n        unet.load_state_dict(unet_ckpt, strict=True)",
             "        with torch.device('meta'):\n            unet = UNet2DConditionModel(**config)\n            unet = UNet2p5DConditionModel(unet)\n        unet_ckpt = torch.load(unet_ckpt_path, map_location='cpu', weights_only=True, mmap=True)\n        unet.load_state_dict(unet_ckpt, strict=True, assign=True)"),
        ],
        'ARCADIA_PATCH_UNET_FP16_META_MMAP_ASSIGN',
    )

    # 2) pipelines.py: Delight no-op + sequential CPU offload.
    _patch_file(
        '/content/Hunyuan3D-2/hy3dgen/texgen/pipelines.py',
        [
            ("        self.models['delight_model'] = Light_Shadow_Remover(self.config)",
             "        # Delight no-op: hemat RAM/VRAM T4; gambar diteruskan apa adanya.\n        self.models['delight_model'] = lambda image: image.convert('RGB') if hasattr(image, 'convert') else image"),
            ("    def enable_model_cpu_offload(self, gpu_id: Optional[int] = None, device: Union[torch.device, str] = \"cuda\"):\n        self.models['delight_model'].pipeline.enable_model_cpu_offload(gpu_id=gpu_id, device=device)\n        self.models['multiview_model'].pipeline.enable_model_cpu_offload(gpu_id=gpu_id, device=device)",
             "    def enable_model_cpu_offload(self, gpu_id: Optional[int] = None, device: Union[torch.device, str] = \"cuda\"):\n        delight = self.models.get('delight_model')\n        if hasattr(delight, 'pipeline'):\n            delight.pipeline.enable_model_cpu_offload(gpu_id=gpu_id, device=device)\n        self.models['multiview_model'].pipeline.enable_model_cpu_offload(gpu_id=gpu_id, device=device)\n\n    def enable_sequential_cpu_offload(self, gpu_id: Optional[int] = None, device: Union[torch.device, str] = \"cuda\"):\n        delight = self.models.get('delight_model')\n        if hasattr(delight, 'pipeline'):\n            delight.pipeline.enable_sequential_cpu_offload(gpu_id=gpu_id, device=device)\n        self.models['multiview_model'].pipeline.enable_sequential_cpu_offload(gpu_id=gpu_id, device=device)"),
        ],
        'ARCADIA_PATCH_DELIGHT_NOOP_SEQUENTIAL_OFFLOAD',
    )

    # Buang bytecode lama agar patch benar-benar dipakai import berikutnya.
    for cache in pathlib.Path('/content/Hunyuan3D-2/hy3dgen/texgen').rglob('__pycache__'):
        shutil.rmtree(cache, ignore_errors=True)
    print('✅ Patch tekstur T4 siap.')

import time

if tahap_selesai('texture'):
    print('⏭️  04-textured.glb sudah ada di Drive, tekstur dilewati.')
else:
    import torch, trimesh
    from hy3dgen.texgen import Hunyuan3DPaintPipeline

    dimuat = trimesh.load(PATH['shape'], force='mesh')
    mesh = dimuat
    if hasattr(dimuat, 'geometry'):      # Scene -> gabung jadi satu mesh
        bagian = list(dimuat.geometry.values())
        mesh = bagian[0] if len(bagian) == 1 else trimesh.util.concatenate(bagian)

    try:
        t0 = time.time()
        paint = Hunyuan3DPaintPipeline.from_pretrained('tencent/Hunyuan3D-2')
        paint.enable_sequential_cpu_offload()  # sequential offload: wajib hemat VRAM T4
        bertekstur = paint(mesh, image=img_ref)
        tmp = path_tmp('texture')
        bertekstur.export(tmp)
        finalisasi('texture', tmp)
        del paint, bertekstur; gc.collect(); torch.cuda.empty_cache()
        print(f'✅ Tekstur selesai dalam {(time.time()-t0)/60:.1f} menit.')
    except Exception as e:
        print('⚠️ Tekstur gagal:', repr(e))
        print('03-shape.glb tetap aman di Drive. Run All lagi untuk mencoba')
        print('tekstur saja (tahap foto/rembg/shape akan dilewati), atau turunkan')
        print('OCTREE di Konfigurasi. Bentuk saja juga boleh dikirim ke Adi.')

print(f'📂 {FOLDER}')
for t in URUTAN:
    ok = tahap_selesai(t)
    ukuran = f"{os.path.getsize(PATH[t])/1e6:.2f} MB" if ok else '-'
    print(f'  {"✅" if ok else "⬜"} {TAHAP[t]:18s} {ukuran}')

hasil = PATH['texture'] if tahap_selesai('texture') else \
        PATH['shape'] if tahap_selesai('shape') else None
assert hasil, 'Belum ada GLB. Lihat tahap yang ⬜ di atas dan pesan errornya.'

try:
    import trimesh
    m = trimesh.load(hasil)
    geoms = list(m.geometry.values()) if hasattr(m, 'geometry') else [m]
    print('Geometri:', len(geoms),
          '| faces:', sum(len(g.faces) for g in geoms),
          '| bounds:', [round(float(x), 2) for x in m.bounds.flatten()])
except Exception as e:
    print('cek mesh:', e)

from google.colab import files
files.download(hasil)
print(f'✅ {os.path.basename(hasil)} terunduh (aslinya tetap di Drive).')
print(f'Kirim file itu ke Adi. Karakter berikutnya: ganti NAMA, Run All lagi.')
