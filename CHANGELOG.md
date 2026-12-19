## [1.84.0] - 2026-12-19

### Mejorado
- Soporte de metadatos incrustados y miniatura en descargas de audio (FFmpegMetadata + EmbedThumbnail)
- Selector de tema claro/oscuro en la GUI (se recuerda)
- User-Agent actualizado a Chrome 166
- Reintentos de descargas directas con backoff exponencial
- Versión unificada a 1.84.0
- Mejoras de estabilidad y experiencia de usuario

## [1.83.0] - 2026-12-18

### Mejorado
- Configuraciones de descarga más razonables y estables (fragmentos concurrentes a 16, reintentos a 20, chunks de 8MB)
- Corregido bug en lógica de reintentos de descargas directas
- Timeout reducido a valores prácticos para evitar bloqueos largos
- Mejor estabilidad general y menor riesgo de rate-limiting
- Versión unificada a 1.83.0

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
