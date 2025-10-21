"""
Configuración centralizada para bulk-transcriber.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Límites de Gemini Flash API
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_MAX_TOKENS_PER_REQUEST = 1_000_000
GEMINI_MAX_AUDIO_DURATION_HOURS = 8.4
GEMINI_RPM = 15  # Requests per minute
GEMINI_TPM = 1_000_000  # Tokens per minute
GEMINI_RPD = 1_500  # Requests per day
TOKENS_PER_SECOND = 32

# Configuración de segmentación
CHUNK_DURATION_SECONDS = 7 * 60 * 60  # 7 horas
TARGET_AUDIO_FORMAT = "mp3"
TARGET_AUDIO_BITRATE = "128k"
TARGET_AUDIO_SAMPLE_RATE = "44100"

# Rate limiting
MIN_SECONDS_BETWEEN_REQUESTS = 60 / GEMINI_RPM + 0.5
MAX_RETRIES = 5
RETRY_BASE_DELAY = 10
RETRY_MAX_DELAY = 300

# Rutas
BASE_DIR = Path(__file__).parent.parent
VIDEOS_DIR = BASE_DIR / "videos"
TEMP_DIR = BASE_DIR / "temp"
OUTPUT_DIR = BASE_DIR / "output"

# Crear directorios si no existen
for dir_path in [VIDEOS_DIR, TEMP_DIR, OUTPUT_DIR]:
    dir_path.mkdir(exist_ok=True)

# Variables de entorno
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "your_api_key_here")

# Configuración de logging
LOG_LEVEL = "INFO"
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = BASE_DIR / "transcription.log"

# Configuración de procesamiento
MAX_FILE_SIZE_WARNING_GB = 1.0
SUPPORTED_VIDEO_EXTENSIONS = ['.mp4', '.avi', '.mov', '.mkv']
OUTPUT_AUDIO_EXTENSION = '.mp3'
CLEANUP_TEMP_FILES = True
VERBOSE_PROGRESS = True