# 📥 DownloaderMD

**Descargador universal para YouTube, MP3 y links directos**  
Interfaz grafica moderna. Funciona en Windows 10+. Rapido, facil y sin complicaciones.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Version](https://img.shields.io/badge/Version-1.85.0-brightgreen)
![Status](https://img.shields.io/badge/Status-Active-success)

---

## ✨ Caracteristicas

- **📺 YouTube y mas**: YouTube, TikTok, Instagram, Threads, X/Twitter, Facebook, Vimeo, Twitch, SoundCloud, Reddit, Dailymotion, Bilibili, Rumble, Odysee, Kick, NicoVideo, BitChute y muchos más sitios compatibles con yt-dlp
- **📑 Playlists**: Descarga listas de reproduccion
- **🎵 Audio**: Extrae audio en mp3, m4a, opus, wav o flac (requiere ffmpeg). Selector de formato en la GUI
- **📝 Subtítulos**: Opción para descargar subtítulos (es/en/all) y miniaturas
- **🌐 Enlaces directos**: Descarga cualquier archivo desde un link directo. Reanuda si el archivo ya existe a medias. Mejor detección de nombre de archivo (sanitizado). Muestra velocidad. Chunks de 8MB y reintentos razonables
- **🎨 Interfaz moderna**: GUI estilo chat, intuitiva con CustomTkinter (incluye 4K). Soporte de cookies y proxy. Botón para limpiar historial, abrir carpeta, **CANCELAR** descarga y checkbox de subtítulos
- **💻 Multiplataforma**: Windows, Linux y macOS
- **📜 Historial**: Ultimas descargas en history.json
- **🍪 Cookies**: soporte para cookies
- **🔒 Proxy**: soporte para proxy
- **🔓 Codigo abierto**: el motor GUI vive en `engine.py`

---

## 📥 Instalacion

### Opcion 1: Descargar el instalador (Recomendado)

1. Ve a la seccion **[Releases](https://github.com/Doriogamer/DownloaderMD/releases)**
2. Descarga `installer.exe` (version mas reciente)
3. Ejecuta el instalador

### Opcion 2: Instalacion manual (Para desarrolladores)

**Requisitos previos:**
- Python 3.11 o superior
- pip
- ffmpeg en el PATH (para audio)

```bash
git clone https://github.com/Doriogamer/DownloaderMD.git
cd DownloaderMD
pip install -r requirements.txt
python main.py
```

---

## 🚀 Como Usar

### Interfaz grafica

1. Abre la aplicacion (`python main.py`)
2. Pega un link en la barra de entrada
3. Selecciona el formato (Video o Audio) y el formato de audio si aplica
4. Elige la calidad (hasta 2160p) y la carpeta de destino
5. Opcional: marca **Subs** para subtítulos, configura cookies.txt y/o proxy
6. Pulsa **DESCARGAR**
7. Usa **CANCELAR** si necesitas detener la descarga
8. Usa el botón **Abrir** para ver la carpeta de descargas

### Linea de comandos

```bash
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --format video --quality 720
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --format mp3 --audio-format opus -o ./Descargas
python main.py "https://ejemplo.com/archivo.zip" --cookies cookies.txt --proxy http://127.0.0.1:8080 --subtitles
```

---

## 📦 Dependencias

```
yt-dlp>=2026.12.12
requests>=2.32.0
customtkinter>=6.0.0
Pillow>=13.0.0
```

---

## 📜 Licencia

MIT. Autor: **Doriogamer** — [GitHub](https://github.com/Doriogamer)

Contacto: dalvarezwallace2@gmail.com
