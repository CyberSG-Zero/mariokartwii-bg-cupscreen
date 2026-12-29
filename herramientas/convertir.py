"""Convierte fotos y videos en el mod 'Track Previews'.

  convertir.py                convierte lo que haya en capturas/ (fotos y videos)
  convertir.py --quitar 15c   quita la foto o el video de una pista

El nombre del archivo es el ID o el nombre de la pista: 148.png, DS Yoshi Falls.mp4
Opciones para videos propios: --inicio 2.5 (segundos que se saltan) --duracion 10 (maximo)
"""
import argparse, os, struct, subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps

from pistas import CAPTURAS, MOD, clave, escribir

W, H = 832, 456          # fotos y videos propios
FPS = 30
FOTOS = ('.png', '.jpg', '.jpeg', '.webp', '.bmp')
VIDEOS = ('.mp4', '.mkv', '.mov', '.webm', '.avi')

def cmpr(img):
    """RGB -> CMPR (bloques 8x8 de cuatro DXT1 big-endian)."""
    W, H = img.size
    a = np.asarray(img.convert('RGB'), dtype=np.int32)
    b = a.reshape(H//4, 4, W//4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3).astype(np.float32)
    # extremos sobre el eje principal de cada bloque
    m = b.mean(1, keepdims=True); d = b - m
    cov = np.einsum('nij,nik->njk', d, d)
    v = np.ones((len(b), 3), np.float32)
    for _ in range(6):
        v = np.einsum('njk,nk->nj', cov, v); v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
    t = np.einsum('nij,nj->ni', d, v)
    hi = np.clip(m[:, 0] + v * t.max(1, keepdims=True), 0, 255); lo = np.clip(m[:, 0] + v * t.min(1, keepdims=True), 0, 255)
    def q(c):
        r = np.rint(c * np.array([31, 63, 31]) / 255).astype(np.uint32)
        return r[:, 0] << 11 | r[:, 1] << 5 | r[:, 2]
    def dq(c): return np.stack([(c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31], 1)
    c0, c1 = q(hi), q(lo); c0, c1 = np.maximum(c0, c1), np.minimum(c0, c1)
    p0, p1 = dq(c0), dq(c1)
    pal = np.stack([p0, p1, (p0*5 + p1*3)/8, (p0*3 + p1*5)/8], 1)  # mezcla 3/8 del hardware de Wii
    i = ((b[:, :, None] - pal[:, None]) ** 2).sum(3).argmin(2).astype(np.uint32)
    i[c0 == c1] = 0  # c0==c1 activa el modo con transparencia
    bits = (i << np.arange(30, -2, -2, dtype=np.uint32)).sum(1).astype(np.uint32)
    blk = np.zeros((len(b), 8), np.uint8)
    blk[:, 0:2] = c0.astype('>u2').view(np.uint8).reshape(-1, 2); blk[:, 2:4] = c1.astype('>u2').view(np.uint8).reshape(-1, 2)
    blk[:, 4:8] = bits.astype('>u4').view(np.uint8).reshape(-1, 4)
    return blk.reshape(H//8, 2, W//8, 2, 8).transpose(0, 2, 1, 3, 4).tobytes()

def tpl(img):
    W, H = img.size
    head = struct.pack('>5I', 0x0020AF30, 1, 0xC, 0x14, 0) + struct.pack('>HHII4If4B', H, W, 14, 0x40, 0, 0, 1, 1, 0.0, 0, 0, 0, 0)
    return head.ljust(0x40, b'\0') + cmpr(img)

def escribir_video(destino, cuadros):
    """Cabecera 'TPVD' + un TPL por fotograma (ver CourseImagePreview.cpp)."""
    tmp, n, tam = destino.with_suffix('.tmp'), 0, 0
    with open(tmp, 'wb') as f:
        f.write(bytes(0x20))
        for im in cuadros:
            d = tpl(im); tam = len(d); assert tam % 0x20 == 0 and tam <= 0x30000
            f.write(d); n += 1
        f.seek(0); f.write(struct.pack('>4s4I12x', b'TPVD', 1, n, tam, 60 // FPS))
    if n == 0: tmp.unlink(); raise ValueError('el video no tiene fotogramas en ese intervalo')
    tmp.replace(destino)

def cuadros_ffmpeg(ruta, inicio, duracion):
    import imageio_ffmpeg
    filtro = f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}'
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-ss', str(inicio), '-t', str(duracion), '-i', str(ruta),
                          '-an', '-vf', filtro, '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    while len(d := p.stdout.read(W * H * 3)) == W * H * 3: yield Image.frombytes('RGB', (W, H), d)
    if p.wait(): raise ValueError('ffmpeg no pudo leer el video')

def poner(ident, tipo):
    """Cada pista tiene foto o video, no ambos."""
    (MOD / (f'tp_{ident}.tpl' if tipo == 'video' else f'tv_{ident}.bin')).unlink(missing_ok=True)

def hacer_propio(t):
    ident, ruta, inicio, duracion = t
    try:
        if ruta.suffix.lower() in VIDEOS:
            escribir_video(MOD / f'tv_{ident}.bin', cuadros_ffmpeg(ruta, inicio, duracion)); poner(ident, 'video')
        else:
            (MOD / f'tp_{ident}.tpl').write_bytes(tpl(ImageOps.fit(Image.open(ruta).convert('RGB'), (W, H), Image.LANCZOS))); poner(ident, 'foto')
        return f'  {ident}  {ruta.name}'
    except Exception as e: return f'  ERROR en {ruta.name}: {e}'

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--quitar', nargs='+', default=[], metavar='ID')
    ap.add_argument('--inicio', type=float, default=0); ap.add_argument('--duracion', type=float, default=10)
    a = ap.parse_args()
    if not (MOD / 'bg.brlyt.MenuSingle').exists(): raise SystemExit('Instala antes el mod con Instalar.bat.')
    filas = escribir()
    por_id, por_nombre = {r['id'] for r in filas}, {}
    for r in filas: por_nombre.setdefault(clave(r['nombre']), []).append(r['id'])
    for q in a.quitar:
        q = q.lower()
        if q not in por_id: print('ID desconocido:', q); continue
        (MOD / f'tp_{q}.tpl').unlink(missing_ok=True); (MOD / f'tv_{q}.bin').unlink(missing_ok=True); print('quitada', q)

    propios = {}
    for f in sorted(CAPTURAS.iterdir(), key=lambda f: f.suffix.lower() in VIDEOS):  # los videos ganan a las fotos
        if f.suffix.lower() not in FOTOS + VIDEOS: continue
        ids = [f.stem.lower()] if f.stem.lower() in por_id else por_nombre.get(clave(f.stem), [])
        if len(ids) != 1:
            print('ignorada:', f.name, '->', f'nombre repetido, usa uno de estos IDs: {ids}' if ids else 'no coincide con ningun nombre o ID de pistas.csv'); continue
        propios[ids[0]] = (ids[0], f, a.inicio, a.duracion)
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as ex:
        for r in ex.map(hacer_propio, propios.values()): print(r)
    escribir()
    v, p = list(MOD.glob('tv_*.bin')), list(MOD.glob('tp_*.tpl'))
    print(f'El mod tiene {len(v)} videos y {len(p)} fotos ({sum(x.stat().st_size for x in v + p) / 1e6:.0f} MB).')

if __name__ == '__main__': main()
