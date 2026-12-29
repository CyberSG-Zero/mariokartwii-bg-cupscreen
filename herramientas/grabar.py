"""Graba una pista con la copia aislada de grabadora/ (la crea preparar.ps1). Lo usa lote.py."""
import ctypes, ctypes.wintypes as wt, struct, subprocess, time
from pathlib import Path
from pistas import RR, u16, u32
AQUI = Path(__file__).resolve().parent
G = AQUI.parent / 'grabadora'
EXE = G / 'Recomp/Install/RetroRewind/RetroRewind.exe'
LOGS = G / 'Recomp/UserData/Logs'
SALIDA = AQUI.parent / 'grabaciones'
user32 = ctypes.windll.user32
user32.SetProcessDPIAware()

def ranuras():
    """Ranura original (0-0x1F) que usa cada pista: decide sus objetos y musica."""
    r, base = {}, 0x100
    for modo in ('RT', 'CT', 'BT'):
        d = (RR / f'Binaries/Config{modo}.pul').read_bytes(); c = u32(d, 12); n = u16(d, c + 12) * 4
        for i in range(n): r[f'{base + i:03x}'] = d[c + 0x1C + i * 8]
        base += n
    return r

def ventana(pid):
    r = []
    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def f(h, _):
        p = wt.DWORD(); user32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and user32.IsWindowVisible(h): r.append(h)
        return True
    user32.EnumWindows(f, 0)
    return r[0] if r else None

def grabar(ident, ranura, limite=45, carrera=0):
    """carrera=N: en vez de la presentacion, guarda N segundos de carrera (tras la salida). Deja <id>.txt con el inicio."""
    if carrera: limite = 60 + carrera
    import imageio_ffmpeg
    SALIDA.mkdir(exist_ok=True); destino = SALIDA / f'{ident}.mkv'; tmp = SALIDA / f'{ident}.tmp.mkv'
    (G / 'RetroRewind/RetroRewind6/Patches/capture.bin').write_bytes(struct.pack('>I28x', int(ident, 16)))
    frente = user32.GetForegroundWindow()
    si = subprocess.STARTUPINFO(); si.dwFlags = subprocess.STARTF_USESHOWWINDOW; si.wShowWindow = 4  # SW_SHOWNOACTIVATE
    t0 = time.time(); juego = subprocess.Popen([str(EXE), f'--race={ranura}', '--race-cpu'], cwd=EXE.parent, startupinfo=si, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ff = None; tff = salida = None; inicio = fin = None; error = None; pos = 0; log = None; resto = ''
    try:
        while True:
            if juego.poll() is not None: error = f'el juego se cerro (codigo {juego.returncode})'; break
            if time.time() - t0 > limite: error = 'tiempo agotado'; break
            if ff is None and (h := ventana(juego.pid)):
                # HWND_BOTTOM: la captura funciona aunque la ventana quede detras de las del usuario
                user32.SetWindowPos(wt.HWND(h), wt.HWND(1), 0, 0, 0, 0, 0x13)
                if frente and user32.GetForegroundWindow() == h: user32.SetForegroundWindow(wt.HWND(frente))
                ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-f', 'lavfi', '-i',
                    f'gfxcapture=hwnd={h}:capture_cursor=0:max_framerate=60,hwdownload,format=bgra', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '12',
                    '-pix_fmt', 'yuv420p', str(tmp)], stdin=subprocess.PIPE, stderr=subprocess.PIPE); tff = time.time()
            log = log or next(iter(LOGS.glob(f'*_pid{juego.pid}/console.log')), None)
            if log:
                with open(log, 'rb') as f: f.seek(pos); d = f.read(); pos += len(d)
                resto += d.decode('latin1')
                if inicio is None and '[Recorder] stage 0' in resto: inicio = time.time() - t0
                if carrera:
                    tras = resto.rpartition('[Recorder] section 20')
                    if salida is None and tras[1] and '[Recorder] stage 2' in tras[2]: salida = time.time()
                    if salida and time.time() > salida + carrera + 5: fin = time.time() - t0; break
                elif inicio and (resto.count('[Recorder] section') > 1 or time.time() - t0 > inicio + 25): fin = time.time() - t0; break
            time.sleep(0.03)
    finally:
        if ff:
            try: _, e = ff.communicate(b'q', timeout=10)
            except subprocess.TimeoutExpired: ff.kill(); e = b'ffmpeg no termino'
            if e: error = error or e.decode('latin1')[-300:]
        if juego.poll() is None: juego.kill(); juego.wait()
    if f'winning {ident}' not in resto and not error: error = 'se cargo otra pista'
    if error: tmp.unlink(missing_ok=True); return f'{ident} ERROR: {error}'
    tmp.replace(destino)
    if carrera: (SALIDA / f'{ident}.txt').write_text(f'{salida - tff:.2f}')
    return f'{ident} ok: carga {inicio:.1f} s, presentacion {fin - inicio:.1f} s, total {time.time() - t0:.1f} s, {destino.stat().st_size / 1e6:.0f} MB'
