"""Lee los Config*.pul de Retro Rewind y escribe pistas.csv (id, modo, copa, nombre, fondo)."""
import csv, json, os, re, struct, unicodedata
from pathlib import Path
AQUI = Path(__file__).resolve().parent
CT = Path(os.environ['APPDATA']) / 'CT-MKWII'
MOD = CT / 'Mods' / 'Track Previews'
CAPTURAS = AQUI.parent / 'capturas'

def _rr():
    try: r = json.loads((CT / 'Recomp/Install/install-state.json').read_text(encoding='utf-8-sig')).get('RetroRewindRoot')
    except OSError: r = None
    return Path(r) if r else CT / 'RetroRewind/RetroRewind6'
RR = _rr()

def u16(d, o): return struct.unpack_from('>H', d, o)[0]
def u32(d, o): return struct.unpack_from('>I', d, o)[0]

def nombres(d, off):
    o, bloques = off + 0x20, {}
    for _ in range(u32(d, off + 0xC)):
        bloques[d[o:o+4]] = o; o += u32(d, o + 4)
    inf, dat, mid = bloques[b'INF1'], bloques[b'DAT1'], bloques[b'MID1']
    size, out = u16(d, inf + 0xA), {}
    for i in range(u16(d, mid + 8)):
        c, s = dat + 8 + u32(d, inf + 0x10 + i * size), ''
        while (ch := u16(d, c)) != 0:
            if ch == 0x1A: c += d[c + 2]; continue
            s += chr(ch); c += 2
        out[u32(d, mid + 0x10 + i * 4)] = s.strip()
    return out

def leer():
    filas, base = [], 0
    for modo in ('RT', 'CT', 'BT'):
        d = (RR / f'Binaries/Config{modo}.pul').read_bytes()
        cups, bmg = u32(d, 12), u32(d, 16)
        n = u16(d, cups + 12) * 4; txt = nombres(d, bmg)
        for i in range(n):
            nombre = txt.get(0x20000 + i, '').rstrip('* ').strip()
            filas.append(dict(id=f'{0x100 + base + i:03x}', modo=modo, copa=i // 4 + 1, fila=i % 4 + 1, nombre=nombre))
        base += n
    return filas

def clave(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', s)

def escribir():
    filas = leer()
    with open(AQUI.parent / 'pistas.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, ['id', 'modo', 'copa', 'fila', 'nombre', 'fondo'], delimiter=';'); w.writeheader()
        for r in filas: w.writerow(r | {'fondo': 'video' if (MOD / f"tv_{r['id']}.bin").exists() else 'foto' if (MOD / f"tp_{r['id']}.tpl").exists() else ''})
    return filas

if __name__ == '__main__': print(len(escribir()), 'pistas en pistas.csv')
