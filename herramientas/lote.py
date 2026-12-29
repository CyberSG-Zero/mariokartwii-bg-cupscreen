"""Graba y convierte presentaciones en lote. Se puede cortar y volver a lanzar: sigue donde iba.

  lote.py                      todas las pistas de carrera que falten
  lote.py 148 149              solo esas (las repite aunque ya esten hechas)
  lote.py --carrera 148        graba 14 s de carrera en vez de la presentacion
  lote.py --presentacion 185   fuerza la presentacion en las pistas de la lista CARRERA
"""
import ctypes, shutil, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import convertir as C
from grabar import grabar, ranuras, SALIDA
from pistas import escribir, clave, CAPTURAS, MOD
from recortar import tramo
AQUI = Path(__file__).resolve().parent
HECHAS, FALLOS = AQUI.parent / 'grabadas.txt', AQUI.parent / 'fallos.txt'
TAM = (640, 352)
# Pistas de Retro Rewind 6.14.3 cuya presentacion no ensena el circuito (camaras bajo el suelo, casi a oscuras o sin presentacion):
# se graba un trozo de carrera. id: (segundos tras la salida, duracion)
NORMAL = (3.5, 14.0)
CARRERA = dict.fromkeys('102 1d5 20b 185 17e 188 189 1b2 1ff 20c 21d 219 180 179 23a 18e 16c 17a 18b 18f 199 1f2 1ec 108 237 17c'.split(), NORMAL)
CARRERA |= {'247': (1.7, 5.0), '19c': (1.7, 8.0)}  # tramos cortos: despues el kart se cae

def convertir(ident):
    mkv = SALIDA / f'{ident}.mkv'
    try:
        marca = mkv.with_suffix('.txt')  # la deja el modo carrera: momento de la salida
        ini, dur = tramo(mkv) if not marca.exists() else (0, 0)
        if marca.exists(): espera, dur = CARRERA.get(ident, NORMAL); ini = float(marca.read_text()) + espera
        if not 5 <= dur <= 26: return ident, f'duracion rara ({dur:.1f} s)'
        C.W, C.H = TAM
        C.escribir_video(MOD / f'tv_{ident}.bin', C.cuadros_ffmpeg(mkv, ini, dur)); C.poner(ident, 'video')
        return ident, None
    except Exception as e: return ident, f'conversion: {e}'
    finally:
        for f in (mkv, mkv.with_suffix('.txt')): f.unlink(missing_ok=True)

def main():
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000003)  # sin suspension ni apagado de pantalla mientras trabaja
    filas = escribir(); nombre = {r['id']: r['nombre'] for r in filas}; slots = ranuras()
    hechas = set(HECHAS.read_text().split()) if HECHAS.exists() else set()
    propios = {clave(f.stem) for f in CAPTURAS.iterdir()}  # lo que haya puesto el usuario no se toca
    if not MOD.is_dir(): sys.exit('Instala antes el mod con Instalar.bat.')
    ids = [i.lower() for i in sys.argv[1:] if not i.startswith('--')] or [r['id'] for r in filas if r['modo'] != 'BT' and r['id'] not in hechas
                                               and r['id'] not in propios and clave(r['nombre']) not in propios]
    malas = [i for i in ids if i not in slots]
    if malas: sys.exit(f'ID desconocido: {malas}. Los IDs estan en pistas.csv.')
    def modo(i): return 14 if '--carrera' in sys.argv or (i in CARRERA and '--presentacion' not in sys.argv) else 0
    libre, falta = shutil.disk_usage(MOD).free / 1e9, len(ids) * 0.085 + 2  # cada video ocupa dos veces: en el mod y en Patches
    if libre < falta: sys.exit(f'Falta espacio: hacen falta unos {falta:.0f} GB y hay {libre:.0f} GB libres.')
    print(f'{len(ids)} pistas por grabar, unos {max(1, len(ids) * 0.45):.0f} min. Se puede cerrar y seguir en otro momento.', flush=True)
    fallos, t0 = {}, time.time()
    def anotar(f):
        i, e = f.result()
        if e: fallos[i] = e; print(f'{i} ERROR {nombre[i]}: {e}', flush=True)
        else:
            hechas.add(i); HECHAS.write_text('\n'.join(sorted(hechas)))
    with ProcessPoolExecutor(2) as ex:
        pendientes = []
        for n, i in enumerate(ids, 1):
            for intento in range(2):
                r = grabar(i, slots[i], carrera=modo(i)) if not (SALIDA / f'{i}.mkv').exists() else f'{i} ya estaba grabada'
                if 'ERROR' not in r: break
            print(f'[{n}/{len(ids)} {(time.time() - t0) / 60:.0f} min] {nombre[i]}: {r}', flush=True)
            if 'ERROR' in r: fallos[i] = r.split('ERROR: ')[-1]; continue
            f = ex.submit(convertir, i); f.add_done_callback(anotar); pendientes.append(f)
            while sum(not p.done() for p in pendientes) > 3: time.sleep(0.5)
    escribir()
    FALLOS.write_text('\n'.join(f'{i};{nombre[i]};{e}' for i, e in fallos.items()), encoding='utf-8')
    print(f'FIN: {len(ids) - len(fallos)} bien, {len(fallos)} fallos, {(time.time() - t0) / 60:.0f} min', flush=True)

if __name__ == '__main__': main()
