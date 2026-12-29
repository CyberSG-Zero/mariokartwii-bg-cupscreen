"""Hoja de contactos de los videos YA convertidos: revisar.py salida.png id id ... (6 momentos por pista)"""
import sys, struct, numpy as np
from PIL import Image, ImageDraw
from pistas import MOD
def cuadro(d):
    H, W = struct.unpack('>HH', d[0x14:0x18])
    b = np.frombuffer(d[0x40:0x40 + W*H//2], np.uint8).reshape(H//8, W//8, 2, 2, 8).transpose(0, 2, 1, 3, 4).reshape(-1, 8)
    c0 = b[:, 0].astype(int) << 8 | b[:, 1]; c1 = b[:, 2].astype(int) << 8 | b[:, 3]
    f = lambda c: np.stack([(c >> 11)*255/31, (c >> 5 & 63)*255/63, (c & 31)*255/31], 1); p, q = f(c0), f(c1)
    pal = np.stack([p, q, (p*5+q*3)/8, (p*3+q*5)/8], 1)
    i = (b[:, 4:8].copy().view('>u4')[:, 0].astype(np.uint32)[:, None] >> np.arange(30, -2, -2, dtype=np.uint32)) & 3
    return Image.fromarray(pal[np.arange(len(pal))[:, None], i].reshape(H//4, W//4, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(H, W, 3).astype('uint8'))
def abrir(ident, n=6):
    r = []
    with open(MOD / f'tv_{ident}.bin', 'rb') as f:
        m, v, cnt, tam, k = struct.unpack('>4s4I', f.read(20)); assert m == b'TPVD' and f.seek(0, 2) == 32 + cnt*tam
        for j in range(n): f.seek(32 + int((j + 0.5) * cnt / n) * tam); r.append(cuadro(f.read(tam)))
    return r
if __name__ == '__main__':
    ids = sys.argv[2:]; s = Image.new('RGB', (6*200 + 40, 112*len(ids))); d = ImageDraw.Draw(s)
    for y, i in enumerate(ids):
        d.text((4, y*112 + 48), i, fill='white')
        for x, im in enumerate(abrir(i)): s.paste(im.resize((198, 110)), (40 + x*200, y*112))
    s.save(sys.argv[1])
