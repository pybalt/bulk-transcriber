"""
División de archivos de audio en chunks para respetar límites de API.
"""

from pydub import AudioSegment
from pathlib import Path
import math
import logging
from config import (
    CHUNK_DURATION_SECONDS,
    TARGET_AUDIO_FORMAT,
    TARGET_AUDIO_BITRATE
)

logger = logging.getLogger(__name__)


def split_audio(input_path: str, output_dir: str, chunk_duration_seconds: int = None) -> list[str]:
    """
    Divide un archivo de audio en chunks de duración específica.
    
    Args:
        input_path: Ruta al archivo MP3 completo
        output_dir: Directorio donde guardar los chunks
        chunk_duration_seconds: Duración máxima de cada chunk en segundos
        
    Returns:
        list[str]: Lista de rutas a los archivos de chunks creados
    """
    if chunk_duration_seconds is None:
        chunk_duration_seconds = CHUNK_DURATION_SECONDS
    
    logger.info(f"Dividiendo audio: {Path(input_path).name}")
    logger.info(f"Duración máxima por chunk: {chunk_duration_seconds/3600:.1f} horas")
    
    try:
        # Cargar audio
        audio = AudioSegment.from_mp3(input_path)
        total_duration_ms = len(audio)
        chunk_duration_ms = chunk_duration_seconds * 1000
        
        # Calcular número de chunks
        num_chunks = math.ceil(total_duration_ms / chunk_duration_ms)
        total_duration_minutes = total_duration_ms / 60000
        
        logger.info(f"Audio de {total_duration_minutes:.1f} min será dividido en {num_chunks} chunk(s)")
        
        # Crear directorio de salida
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Si el audio es más corto que chunk_duration, crear un solo archivo
        if num_chunks == 1:
            logger.info("Audio más corto que límite de chunk, creando archivo único")
            chunk_filename = "chunk_0001.mp3"
            chunk_path = output_path / chunk_filename
            
            logger.info(f"Creando {chunk_filename} ({total_duration_minutes:.1f} min)")
            audio.export(str(chunk_path), format=TARGET_AUDIO_FORMAT, bitrate=TARGET_AUDIO_BITRATE)
            
            return [str(chunk_path)]
        
        # Dividir y guardar
        chunk_paths = []
        for i in range(num_chunks):
            start_ms = i * chunk_duration_ms
            end_ms = min((i + 1) * chunk_duration_ms, total_duration_ms)
            
            # Extraer segmento
            chunk = audio[start_ms:end_ms]
            chunk_filename = f"chunk_{i+1:04d}.mp3"
            chunk_path = output_path / chunk_filename
            
            chunk_duration_minutes = len(chunk) / 60000
            logger.info(f"Creando {chunk_filename} ({chunk_duration_minutes:.1f} min)")
            
            # Exportar chunk
            chunk.export(str(chunk_path), format=TARGET_AUDIO_FORMAT, bitrate=TARGET_AUDIO_BITRATE)
            chunk_paths.append(str(chunk_path))
        
        logger.info(f"Audio dividido exitosamente en {len(chunk_paths)} chunk(s)")
        return chunk_paths
        
    except Exception as e:
        logger.error(f"Error dividiendo audio: {e}")
        raise


def estimate_chunk_count(total_duration_seconds: float, chunk_duration_seconds: int = None) -> int:
    """
    Estima el número de chunks necesarios para un audio de duración específica.
    
    Args:
        total_duration_seconds: Duración total del audio en segundos
        chunk_duration_seconds: Duración máxima por chunk
        
    Returns:
        int: Número estimado de chunks
    """
    if chunk_duration_seconds is None:
        chunk_duration_seconds = CHUNK_DURATION_SECONDS
    
    return math.ceil(total_duration_seconds / chunk_duration_seconds)


def cleanup_chunks(chunk_paths: list[str]):
    """
    Limpia archivos de chunks después del procesamiento.
    
    Args:
        chunk_paths: Lista de rutas a chunks a eliminar
    """
    cleaned_count = 0
    
    for chunk_path in chunk_paths:
        try:
            chunk_file = Path(chunk_path)
            if chunk_file.exists():
                chunk_file.unlink()
                cleaned_count += 1
        except Exception as e:
            logger.warning(f"No se pudo eliminar chunk {chunk_path}: {e}")
    
    logger.info(f"Limpiados {cleaned_count} archivos de chunks")