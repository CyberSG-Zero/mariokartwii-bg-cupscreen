# Track Previews

[English](README.en.md)

Mod para **Mario Kart Wii** con **Retro Rewind** que muestra un video o una foto de cada pista de fondo en la pantalla *Courses*, mientras la eliges.

![Pantalla Courses con el video de la pista de fondo](docs/courses.jpg)

> [!WARNING]
> **Solo para jugar offline.** Este mod cambia el código de Retro Rewind y no incluye su anti-trampas.
> Si juegas online con él instalado podrías acabar baneado. Ejecuta antes `Desinstalar.bat`.

## Qué necesitas

- Windows y [WheelWizard](https://github.com/TeamWheelWizard/WheelWizard) con **WiiCompiled** (probado con la 0.9.12 y la 0.9.14). No funciona en Dolphin ni en una Wii.
- **Retro Rewind 6.14.3**, esa versión exacta.
- Tu propia copia de Mario Kart Wii, versión **USA (RMCE01)**.
- Haber abierto el juego al menos una vez, y conexión a internet.

## Instalar

1. Descarga `TrackPreviews-6.14.3.zip` de la [última versión](https://github.com/CyberSG-Zero/mariokartwii-bg-cupscreen/releases/latest) y descomprímelo entero en una carpeta que vayas a conservar.
2. Cierra el juego y WheelWizard.
3. Doble clic en **`Instalar.bat`**. Tarda uno o dos minutos.
4. Abre el juego desde WheelWizard, con el mod «Track Previews» activado.

Si Windows avisa al abrir el `.bat`: *Más información → Ejecutar de todas formas*.

Al terminar tendrás video en las 32 pistas originales, sacado de tu propia copia del juego. Las demás conservan el fondo normal hasta que les pongas uno.

## Añadir el resto de pistas

Este repositorio **no incluye videos**, porque son imágenes del juego. Hay dos formas de tenerlos:

### Grabarlos automáticamente

Doble clic en **`Grabar videos.bat`**. Abre cada pista en una copia aparte del juego, graba su presentación y la convierte.

- Son 328 pistas y tarda **unas 2 horas y media**. Puedes cerrar la ventana y volver a abrirla: sigue donde iba.
- Necesita **unos 32 GB libres** y [Python 3.10 o posterior](https://www.python.org/downloads/) de 64 bits.
- Necesita Windows 11 o un Windows 10 reciente, por la captura de ventanas.
- No abras el juego ni suspendas el equipo mientras graba.
- Tu instalación y tu partida no se tocan. Al terminar puedes borrar la carpeta `grabadora`: bórrala desde el Explorador.
- **No compartas la carpeta `grabadora`**: contiene una copia de tu partida, con tu perfil del juego.

Para algunas pistas, desde una terminal: `"Grabar videos.bat" 148 149`. Los ID están en `pistas.csv`, que se crea la primera vez. Con `--carrera` graba un trozo de carrera en vez de la presentación.

### Usar tus fotos y videos

1. Guárdalos en `capturas` con el ID o el nombre de la pista: `148.png`, `DS Yoshi Falls.mp4`.
2. Doble clic en **`Convertir capturas.bat`** (también necesita Python).

Se usan los 10 primeros segundos de cada video, sin sonido. Se cambia con `--inicio 2.5 --duracion 8`. Para quitar uno: `--quitar 148`.

## Desinstalar

Doble clic en **`Desinstalar.bat`**. Recupera el código oficial, que se guardó al instalar, y mueve los videos a la carpeta `backups` de WheelWizard.

Desactivar el mod en WheelWizard solo quita los videos: **para jugar online hay que desinstalar**.

### Recuperar los videos después de desinstalar

No hace falta volver a grabarlos. **Antes** de reinstalar el mod:

1. Cierra el juego y WheelWizard.
2. Pulsa `Windows + R`, escribe `%APPDATA%\CT-MKWII` y pulsa Intro.
3. Entra en `backups` y busca la carpeta `Track Previews` con la fecha en que desinstalaste, por ejemplo `Track Previews 2026-12-29 144021`.
4. Muévela a la carpeta `Mods` y cámbiale el nombre a `Track Previews`, sin la fecha.
5. Doble clic en **`Instalar.bat`**. Conserva los videos y fotos que ya haya.

## Preguntas frecuentes

**¿Y si Retro Rewind se actualiza?** La actualización reemplaza el código del mod y los videos dejan de verse. El instalador se niega a tocar otra versión: hace falta adaptar el mod.

**¿Funciona en multijugador local?** Sí, probado con 3 y 4 jugadores.

![Courses con tres jugadores](docs/courses-3-jugadores.jpg)

**¿Y las pistas de batalla?** No tienen video.

## Cómo funciona

Retro Rewind se compila en cada PC a partir de `Code.pul`. El mod trae una versión de ese archivo con un añadido ([`track-previews.patch`](codigo-fuente/track-previews.patch)): al resaltar una pista, lee `tv_<id>.bin` (video) o `tp_<id>.tpl` (foto) y lo dibuja en un panel nuevo del fondo del menú. El instalador cambia el archivo, crea ese panel a partir de tu instalación y recompila.

Para compilarlo tú, mira [`codigo-fuente/COMPILAR.md`](codigo-fuente/COMPILAR.md).

## Licencia y créditos

[GPL v3](LICENSE), igual que [Retro Rewind (rr-pulsar)](https://github.com/Retro-Rewind-Team/rr-pulsar), del que deriva. Retro Rewind se apoya a su vez en [Pulsar](https://github.com/MelgMKW/Pulsar) y [mkw-sp](https://github.com/mkw-sp/mkw-sp), ambos con licencia MIT. Sus avisos están en [`codigo-fuente`](codigo-fuente).

Proyecto de aficionados, sin relación con Nintendo ni con los equipos de Retro Rewind, WheelWizard o WiiCompiled. No les pidas ayuda a ellos por problemas de este mod. No se incluye ningún archivo del juego.
