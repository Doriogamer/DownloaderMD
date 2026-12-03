## [1.70.0] - 2026-12-03

### Mejorado
- Version 1.70.0
- Descargas directas: chunks de 256KB, timeout 120s, sanitización de nombres de archivo
- Más sitios de vídeo detectados (Kick, Rumble, Odysee, PeerTube)
- Más reintentos y fragments concurrentes (8) en yt-dlp
- Extensiones adicionales para subtítulos (.ass, .sub)
- GUI ligeramente más ancha y status actualizado
- Documentación actualizada con nota sobre actualización de yt-dlp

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
