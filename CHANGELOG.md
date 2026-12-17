## [1.82.0] - 2026-12-17

### Mejorado
- Fragmentos concurrentes de yt-dlp aumentados a 512 para mayor velocidad
- Descargas directas: chunks de 256MB, timeout de 1200s, 48 reintentos
- Reintentos aumentados en yt-dlp (150) y socket_timeout a 300s
- User-Agent actualizado a Chrome 165
- Más sitios de vídeo reconocidos (Streamable, Imgur, Patreon)
- Soporte de miniaturas (opción en GUI y CLI, writethumbnail)
- Versión unificada a 1.82.0
- Mejoras de estabilidad y velocidad

## [1.81.0] - 2026-12-16

### Mejorado
- Fragmentos concurrentes de yt-dlp aumentados a 384 para mayor velocidad
- Descargas directas: chunks de 128MB, timeout de 900s, 32 reintentos
- Reintentos aumentados en yt-dlp (120) y socket_timeout a 240s
- User-Agent actualizado a Chrome 164
- Más sitios de vídeo reconocidos (Kick, NicoVideo, BitChute)
- Soporte de subtítulos (opción en GUI y CLI, idiomas es/en/all)
- Versión unificada a 1.81.0
- Mejoras de estabilidad y velocidad

## [1.80.0] - 2026-12-15

### Mejorado
- Fragmentos concurrentes de yt-dlp aumentados a 256 para mayor velocidad
- Descargas directas: chunks de 64MB, timeout de 720s, 24 reintentos
- Reintentos aumentados en yt-dlp (100) y socket_timeout a 180s
- User-Agent actualizado a Chrome 163
- Más sitios de vídeo reconocidos (Rumble, Odysee)
- Más extensiones para links directos (.ts)
- Versión unificada a 1.80.0
- Mejoras de estabilidad y velocidad

## [1.79.0] - 2026-12-14

### Mejorado
- Sanitización de nombres de archivo en descargas directas (elimina caracteres inválidos en Windows/Linux/macOS)
- Fragmentos concurrentes de yt-dlp aumentados a 192 para mayor velocidad
- Reintentos aumentados en yt-dlp (80) y socket_timeout a 120s
- Mejor manejo de nombres desde Content-Disposition (sanitizados)
- Versión unificada a 1.79.0
- Mejoras de estabilidad y velocidad

## [1.78.0] - 2026-12-13

### Mejorado
- Requisito yt-dlp actualizado a >=2026.12.12 (última estable)
- Fragmentos concurrentes de yt-dlp aumentados a 160 para mayor velocidad
- Descargas directas: chunks de 48MB, timeout de 600s, 20 reintentos
- Reintentos aumentados en yt-dlp (60)
- User-Agent actualizado a Chrome 162
- Versión unificada a 1.78.0
- Mejoras de estabilidad y velocidad

## [1.77.0] - 2026-12-12

### Mejorado
- Fragmentos concurrentes de yt-dlp aumentados a 128 para mayor velocidad
- Descargas directas: chunks de 32MB, timeout de 600s, 16 reintentos
- Reintentos aumentados en yt-dlp (50)
- User-Agent actualizado
- Versión unificada a 1.77.0
- Mejoras de estabilidad y velocidad

## [1.76.0] - 2026-12-11

### Mejorado
- Fragmentos concurrentes de yt-dlp aumentados a 96 para mayor velocidad
- Descargas directas: chunks de 16MB, timeout de 480s, 12 reintentos
- Reintentos aumentados en yt-dlp (40)
- Versión unificada a 1.76.0
- Mejoras de estabilidad y velocidad

## [1.75.0] - 2026-12-10

### Mejorado
- Botón CANCELAR en la GUI para detener descargas en curso
- Selector de formato de audio (mp3, m4a, opus, wav, flac) en la interfaz
- Fragmentos concurrentes de yt-dlp aumentados a 64
- Descargas directas: chunks de 8MB, timeout de 360s, 10 reintentos
- Reintentos aumentados en yt-dlp (30)
- User-Agent actualizado
- Mejor manejo de cancelación en descargas directas y yt-dlp
- Versión unificada a 1.75.0
- Mejoras de estabilidad y velocidad

## [1.74.0] - 2026-12-09

### Mejorado
- Fragmentos concurrentes de yt-dlp aumentados a 48 para mayor velocidad
- Descargas directas: chunks de 4MB, timeout de 300s, 8 reintentos
- Reintentos aumentados en yt-dlp (25)
- Botón "Abrir" en la GUI para abrir la carpeta de descargas
- Versión unificada a 1.74.0
- Mejoras de estabilidad y velocidad

## [1.73.0] - 2026-12-08

### Mejorado
- Fragmentos concurrentes de yt-dlp aumentados a 32 para mayor velocidad
- Descargas directas: chunks de 2MB, timeout de 240s, 6 reintentos
- Reintentos aumentados en yt-dlp (20)
- Requisito yt-dlp actualizado a >=2026.12.6
- Versión unificada a 1.73.0
- Mejoras de estabilidad y velocidad

## [1.72.0] - 2026-12-06

### Mejorado
- Fragmentos concurrentes de yt-dlp aumentados a 16 para mayor velocidad
- Descargas directas: chunks de 1MB, timeout de 180s, 5 reintentos
- Reintentos aumentados en yt-dlp (15)
- Versión unificada a 1.72.0
- Mejoras menores de estabilidad

## [1.71.0] - 2026-12-05

### Mejorado
- Velocidad de descarga mostrada en tiempo real en la GUI
- Botón para limpiar el historial
- Fragmentos concurrentes de yt-dlp aumentados a 8
- Descargas directas: chunks de 512KB, 3 reintentos, mejor manejo de proxy
- Más extensiones reconocidas (.ass, .m3u8)
- Versión unificada a 1.71.0
- Requisito yt-dlp actualizado a >=2026.12.4

## [1.70.0] - 2026-12-04

### Mejorado
- User-Agent HTTP actualizado a Chrome 159.0.8154.59
- Descargas directas: chunks de 256KB y timeout de 120s
- Fragmentos concurrentes de yt-dlp aumentados a 5
- Versión unificada a 1.70.0 en todos los archivos

## [1.69.0] - 2026-12-01

### Mejorado
- GUI ampliada: campos para cookies.txt y proxy directamente en la interfaz
- Mejor manejo de progreso indeterminado (modo indeterminate)
- Descargas directas: chunks más grandes (128KB), timeout 90s, más extensiones (.srt, .vtt)
- Detección de sitios de vídeo ampliada (incluye Threads)
- Fragments concurrentes en yt-dlp (4)
- Configuración persistente de cookies y proxy
- Version unificada a 1.69.0

## [1.68.0] - 2026-11-30

### Cambiado
- Version 1.68.0
- User-Agent HTTP mantenido en Chrome 159 (estable actual)
- Requisito yt-dlp >=2026.11.23 (ultima estable)
- Mas extensiones reconocidas para links directos (.epub, .cbz, .cbr)
- Documentacion y pagina de GitHub Pages alineados a 1.68.0

## [1.67.0] - 2026-11-29

### Mejorado
- Mejor extracción de nombres de archivo desde Content-Disposition en descargas directas
- Soporte de calidad 2160p (4K) en la GUI
- Manejo más robusto de reanudación (Range / 206)
- Chunks más grandes y timeout aumentado en descargas directas
- Más extensiones reconocidas para links directos
- Documentación y versión unificadas a 1.67.0

## [1.66.0] - 2026-11-28

### Cambiado
- Version 1.66.0
- Unificación de versión en todos los archivos (engine, setup, README, index)
- Mejor manejo de nombres de archivo en descargas directas (decodificación URL)
- Más extensiones soportadas en detección de links directos
- Opción de calidad 1440p en la GUI
- Limpieza de archivos sobrantes del antiguo packing base64
- Documentación y página de GitHub Pages alineados a 1.66.0

## [1.65.0] - 2026-11-27

### Cambiado
- Version 1.65.0
- User-Agent HTTP actualizado a Chrome 159
- Mejor detección de enlaces directos (más extensiones y sitios)
- Documentación alineada a 1.65.0

## [1.64.0] - 2026-11-26

### Cambiado
- Version 1.64.0
- User-Agent HTTP actualizado a Chrome 158 (versión estable actual)
- Mejor detección de enlaces directos (más extensiones)
- Documentación y página de GitHub Pages alineados a 1.64.0

## [1.63.0] - 2026-11-25

### Cambiado
- Version 1.63.0
- Reescrito el motor como código limpio y abierto en engine.py (eliminado packing base64 roto)
- User-Agent HTTP actualizado a Chrome 131
- GUI mejorada con CustomTkinter (modo oscuro, progreso, historial)
- Soporte básico de reanudación en enlaces directos
- CLI más robusto
- Documentación y página de GitHub Pages alineados a 1.63.0

## [1.62.0] - 2026-11-24

### Cambiado
- Version 1.62.0
- Requisito yt-dlp actualizado a >=2026.11.23 (ultima estable)
- User-Agent HTTP actualizado a Chrome 158 (version estable reciente)
- Documentacion y pagina de GitHub Pages alineados a 1.62.0
