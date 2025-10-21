# Bulk Transcriber

Sistema de transcripción automatizada para videos pesados usando Google Gemini Flash API.

## Características

- ✅ Conversión automática de MP4 a MP3
- ✅ División inteligente de videos largos en chunks
- ✅ Procesamiento en lote de múltiples videos
- ✅ Fusión de transcripciones por carpeta
- ✅ Manejo automático de rate limits
- ✅ Reintentos con backoff exponencial
- ✅ Logs detallados del proceso

## Requisitos

### Software
- Python 3.9+
- FFmpeg instalado en el sistema

### Instalación de FFmpeg

**Windows:**
```bash
# Usar Chocolatey
choco install ffmpeg

# O descargar desde: https://ffmpeg.org/download.html
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

## Instalación

1. Clonar o descargar el proyecto:
```bash
git clone <repo-url>
cd bulk-transcriber
```

2. Crear entorno virtual:
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Configurar API key:
```bash
cp .env.example .env
# Editar .env y agregar tu GOOGLE_API_KEY
```

Para obtener una API key de Gemini:
- Ir a: https://makersuite.google.com/app/apikey
- Crear una nueva API key
- Copiarla en el archivo .env

## Uso

### 1. Organizar videos

Colocar los videos en la carpeta `videos/` con la siguiente estructura:

```
videos/
├── clase-01/
│   └── video-parte1.mp4
├── clase-02/
│   ├── video-parte1.mp4
│   └── video-parte2.mp4
└── conferencia/
    └── conferencia-completa.mp4
```

**Notas importantes:**
- Cada carpeta dentro de `videos/` se procesa como un grupo
- Si una carpeta tiene múltiples videos, sus transcripciones se fusionan en un solo archivo
- Los nombres de carpetas deben ser válidos (sin caracteres especiales)

### 2. Ejecutar

```bash
python src/main.py
```

El proceso:
1. Escanea todas las carpetas en `videos/`
2. Para cada video:
   - Lo convierte a MP3
   - Lo divide en chunks de máximo 7 horas
   - Transcribe cada chunk con Gemini Flash
   - Combina las transcripciones
3. Genera un archivo final por carpeta en `output/`

### 3. Resultados

Los archivos de salida estarán en `output/`:
- `clase-01_transcription.txt`
- `clase-02_transcription.txt`
- `conferencia_transcription.txt`

## Límites de la API

**Gemini Flash (Free Tier):**
- 15 requests por minuto
- 1,000,000 tokens por minuto
- 1,500 requests por día
- Máximo 8.4 horas de audio por request

El sistema maneja estos límites automáticamente con:
- Esperas entre requests
- División de audio en chunks apropiados
- Reintentos automáticos si se excede el límite

## Estructura del Proyecto

```
bulk-transcriber/
├── videos/           # INPUT: Colocar videos aquí
├── temp/             # Archivos temporales (auto-limpiado)
├── output/           # OUTPUT: Transcripciones finales
├── src/
│   ├── config.py     # Configuración centralizada
│   ├── converter.py  # MP4 → MP3
│   ├── splitter.py   # División de audio
│   ├── transcriber.py # API Gemini
│   ├── rate_limiter.py # Control de límites
│   ├── merger.py     # Fusión de transcripciones
│   └── main.py       # Orquestador principal
├── .env              # Variables de entorno (crear)
├── requirements.txt  # Dependencias
└── README.md         # Este archivo
```

## Troubleshooting

### Error: "FFmpeg not found"
- Instalar FFmpeg según las instrucciones arriba
- Verificar que está en el PATH: `ffmpeg -version`

### Error: "GOOGLE_API_KEY no configurada"
- Crear archivo `.env` copiando `.env.example`
- Agregar tu API key de Gemini

### Error: "Rate limit exceeded"
- El sistema debería manejarlo automáticamente
- Si persiste, reducir `GEMINI_RPM` en `config.py`

### Transcripción incompleta
- Revisar logs en `transcription.log`
- Verificar que no se excedió el límite diario (1500 requests)

## Logs

El sistema genera logs en:
- **Consola**: Información en tiempo real
- **Archivo**: `transcription.log` (log detallado)

## Estimaciones de Tiempo

Para un video de 2GB (~4-6 horas):
- Conversión: ~5-10 minutos
- División: ~1-2 minutos
- Transcripción: ~20-30 minutos (depende de API)
- **Total aproximado**: 30-45 minutos

Con rate limits, procesar 2 videos de 2GB puede tomar 1-2 horas.

## Licencia

MIT
