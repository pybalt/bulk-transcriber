"""
Conversión de archivos MP4 a MP3 usando pydub.
"""

from pydub import AudioSegment
from pathlib import Path
import logging
from config import (
    TARGET_AUDIO_FORMAT,
    TARGET_AUDIO_BITRATE,
    TARGET_AUDIO_SAMPLE_RATE,
    MAX_FILE_SIZE_WARNING_GB,
    SUPPORTED_VIDEO_EXTENSIONS
)

logger = logging.getLogger(__name__)


def convert_mp4_to_mp3(input_path: str, output_path: str) -> bool:
    """
    Convierte un archivo MP4 a MP3.
    
    Args:
        input_path: Ruta completa al archivo MP4
        output_path: Ruta completa donde guardar el MP3
        
    Returns:
        bool: True si la conversión fue exitosa, False en caso contrario
    """
    try:
        input_file = Path(input_path)
        output_file = Path(output_path)
        
        # Verificar que el archivo de entrada existe
        if not input_file.exists():
            raise FileNotFoundError(f"Archivo no encontrado: {input_path}")
        
        # Verificar extensión soportada
        if input_file.suffix.lower() not in SUPPORTED_VIDEO_EXTENSIONS:
            logger.warning(f"Extensión no soportada: {input_file.suffix}")
        
        # Verificar tamaño del archivo
        file_size_gb = input_file.stat().st_size / (1024**3)
        if file_size_gb > MAX_FILE_SIZE_WARNING_GB:
            logger.warning(f"Archivo grande detectado: {file_size_gb:.2f} GB")
        
        # Crear directorio de salida si no existe
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Convirtiendo {input_file.name} a MP3...")
        
        # Cargar video usando pydub
        audio = AudioSegment.from_file(str(input_path), format="mp4")
        
        # Obtener información del audio
        duration_seconds = len(audio) / 1000
        logger.info(f"Duración del audio: {duration_seconds/60:.1f} minutos")
        
        # Exportar como MP3
        audio.export(
            output_path,
            format=TARGET_AUDIO_FORMAT,
            bitrate=TARGET_AUDIO_BITRATE,
            parameters=["-ar", TARGET_AUDIO_SAMPLE_RATE]
        )
        
        # Verificar que el archivo de salida se creó correctamente
        if not output_file.exists():
            raise Exception("El archivo de salida no se creó correctamente")
        
        output_size_gb = output_file.stat().st_size / (1024**3)
        logger.info(f"Conversión exitosa: {output_file.name}")
        logger.info(f"Tamaño MP3: {output_size_gb:.2f} GB")
        
        return True
        
    except FileNotFoundError as e:
        logger.error(f"Archivo no encontrado: {e}")
        return False
    except Exception as e:
        logger.error(f"Error en conversión: {e}")
        return False


def validate_video_file(input_path: str) -> bool:
    """
    Valida que un archivo de video sea válido para conversión.
    
    Args:
        input_path: Ruta al archivo de video
        
    Returns:
        bool: True si el archivo es válido, False en caso contrario
    """
    try:
        input_file = Path(input_path)
        
        # Verificar que existe
        if not input_file.exists():
            logger.error(f"Archivo no existe: {input_path}")
            return False
        
        # Verificar extensión
        if input_file.suffix.lower() not in SUPPORTED_VIDEO_EXTENSIONS:
            logger.error(f"Extensión no soportada: {input_file.suffix}")
            return False
        
        # Verificar que no esté vacío
        if input_file.stat().st_size == 0:
            logger.error("Archivo vacío")
            return False
        
        # Intentar cargar el audio para verificar que es válido
        try:
            audio = AudioSegment.from_file(str(input_path), format="mp4")
            if len(audio) == 0:
                logger.error("Archivo de video no contiene audio")
                return False
        except Exception as e:
            logger.error(f"Error cargando audio del video: {e}")
            return False
        
        logger.info(f"Archivo válido: {input_file.name}")
        return True
        
    except Exception as e:
        logger.error(f"Error validando archivo: {e}")
        return False


def estimate_conversion_time(file_size_gb: float) -> float:
    """
    Estima el tiempo de conversión basado en el tamaño del archivo.
    
    Args:
        file_size_gb: Tamaño del archivo en GB
        
    Returns:
        float: Tiempo estimado en minutos
    """
    # Estimación basada en experiencia: ~2-5 minutos por GB
    base_time_per_gb = 3.5  # minutos
    return file_size_gb * base_time_per_gb