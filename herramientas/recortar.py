"""Busca en una grabacion el tramo util: el mas largo con imagen, sin fundidos."""
import subprocess, numpy as np, imageio_ffmpeg
def tramo(ruta):
    p = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', str(ruta), '-vf', 'fps=30,scale=64:36,format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    luz = np.frombuffer(p.stdout, np.uint8).reshape(-1, 36, 64).astype(float).mean((1, 2))
    borde = np.flatnonzero(np.diff(np.concatenate(([0], (luz >= 3).astype(int), [0]))))
    a, b = max(borde.reshape(-1, 2), key=lambda t: t[1] - t[0])
    ref = np.median(luz[a + 20:a + 40]); 
    while a < b - 30 and luz[a] < 0.9 * ref: a += 1          # fundido de entrada
    ref = np.median(luz[b - 45:b - 30]); lim = b - 45
    while b > lim and luz[b - 1] < 0.9 * ref: b -= 1         # fundido de salida
    return a / 30, (b - a) / 30
