# Compilar el código

Los dos `Code.pul` de este repositorio son [rr-pulsar](https://github.com/Retro-Rewind-Team/rr-pulsar), commit `5803d8b` (Retro Rewind 6.14.3), con un parche cada uno. Se compilan sin el módulo privado `rr-secure`.

| Archivo | Parche | Uso |
|---|---|---|
| `archivos/Code.pul.6.14.3-trackpreviews` | `track-previews.patch` | El mod |
| `herramientas/Code.pul.6.14.3-grabadora` | `grabadora.patch` | La copia que graba las pistas |

Con las herramientas que pide rr-pulsar instaladas (mira su README):

```sh
git clone https://github.com/Retro-Rewind-Team/rr-pulsar.git
cd rr-pulsar
git checkout 5803d8b
git apply /ruta/a/track-previews.patch
make -j4
```

El resultado queda en `build/Code.pul`. La versión que se ve en el menú incluye el commit, así que la huella del archivo puede no coincidir con la publicada.

Los scripts comprueban las huellas: si usas tu propia compilación, cambia `$HashPropio` en `archivos/comun.ps1`, o `$HashGrabadora` en `herramientas/preparar.ps1`.

## Formato de los videos

`tv_<id>.bin`: cabecera de 0x20 bytes (`TPVD`, versión 1, número de fotogramas, tamaño de cada fotograma, duración de cada uno en sesentavos de segundo) y después un TPL CMPR por fotograma, de 0x30000 bytes como máximo. Todo en big-endian.
