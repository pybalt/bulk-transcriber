"""
Orquestador principal del sistema bulk-transcriber.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
import time
from google import genai

# Imports locales
from config import (
    GOOGLE_API_KEY,
    VIDEOS_DIR,
    TEMP_DIR,
    OUTPUT_DIR,
    CHUNK_DURATION_SECONDS,
    LOG_LEVEL,
    LOG_FORMAT,
    LOG_FILE,
    CLEANUP_TEMP_FILES
)
from converter import convert_mp4_to_mp3, validate_video_file, estimate_conversion_time
from splitter import split_audio, cleanup_chunks
from transcriber import transcribe_audio_file, test_gemini_connection, save_transcription
from merger import merge_transcriptions
from rate_limiter import RateLimiter

# Configurar logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE, encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


def find_videos() -> dict[str, list[Path]]:
    """
    Busca todos los videos en la carpeta videos/ organizados por subcarpeta.
    
    Returns:
        dict: {nombre_carpeta: [lista de rutas a videos MP4]}
    """
    videos_by_folder = {}
    
    if not VIDEOS_DIR.exists():
        logger.error(f"Carpeta de videos no existe: {VIDEOS_DIR}")
        return videos_by_folder
    
    logger.info(f"Escaneando carpeta de videos: {VIDEOS_DIR}")
    
    for folder in VIDEOS_DIR.iterdir():
        if folder.is_dir() and not folder.name.startswith('.'):
            # Buscar archivos de video
            video_files = []
            for ext in ['.mp4', '.avi', '.mov', '.mkv']:
                video_files.extend(folder.glob(f"*{ext}"))
            
            if video_files:
                videos_by_folder[folder.name] = video_files
                logger.info(f"Carpeta '{folder.name}': {len(video_files)} video(s) encontrado(s)")
            else:
                logger.debug(f"Carpeta '{folder.name}': sin videos")
    
    return videos_by_folder


def process_video(video_path: Path, temp_folder: Path, rate_limiter: RateLimiter) -> list[str]:
    """
    Procesa un video completo: conversión, división y transcripción.
    
    Args:
        video_path: Ruta al video MP4
        temp_folder: Carpeta temporal para archivos intermedios
        rate_limiter: Instancia de RateLimiter
        
    Returns:
        list[str]: Lista de textos transcritos (uno por chunk)
    """
    video_name = video_path.stem
    logger.info(f"\n{'='*60}")
    logger.info(f"Procesando video: {video_name}")
    logger.info(f"{'='*60}")
    
    # Validar archivo de video
    if not validate_video_file(str(video_path)):
        raise Exception(f"Archivo de video inválido: {video_name}")
    
    # 1. Convertir MP4 a MP3
    mp3_path = temp_folder / f"{video_name}.mp3"
    logger.info(f"[1/3] Convirtiendo a MP3...")
    
    # Estimar tiempo de conversión
    file_size_gb = video_path.stat().st_size / (1024**3)
    estimated_time = estimate_conversion_time(file_size_gb)
    logger.info(f"Tiempo estimado de conversión: {estimated_time:.1f} minutos")
    
    if not convert_mp4_to_mp3(str(video_path), str(mp3_path)):
        raise Exception(f"Falló conversión de {video_name}")
    
    # 2. Dividir en chunks
    logger.info(f"[2/3] Dividiendo audio en chunks...")
    chunks_folder = temp_folder / f"{video_name}_chunks"
    chunks_folder.mkdir(exist_ok=True)
    
    chunk_paths = split_audio(str(mp3_path), str(chunks_folder), CHUNK_DURATION_SECONDS)
    logger.info(f"Audio dividido en {len(chunk_paths)} chunk(s)")
    
    # 3. Transcribir cada chunk
    logger.info(f"[3/3] Transcribiendo {len(chunk_paths)} chunk(s)...")
    transcriptions = []
    
    for idx, chunk_path in enumerate(chunk_paths, 1):
        logger.info(f"\n--- Transcribiendo chunk {idx}/{len(chunk_paths)} ---")
        try:
            transcription = transcribe_audio_file(chunk_path, rate_limiter)
            transcriptions.append(transcription)
            
            # Guardar transcripción individual (backup)
            trans_backup_path = chunks_folder / f"transcription_{idx:04d}.txt"
            save_transcription(transcription, str(trans_backup_path))
            
            logger.info(f"Chunk {idx} transcrito exitosamente")
            
        except Exception as e:
            logger.error(f"Error transcribiendo chunk {idx}: {e}")
            error_transcription = f"[ERROR EN CHUNK {idx}: {str(e)}]"
            transcriptions.append(error_transcription)
            
            # Guardar error como transcripción
            error_path = chunks_folder / f"error_{idx:04d}.txt"
            save_transcription(error_transcription, str(error_path))
    
    # Limpiar archivos temporales si está configurado
    if CLEANUP_TEMP_FILES:
        try:
            mp3_path.unlink()  # Eliminar MP3 temporal
            cleanup_chunks(chunk_paths)  # Eliminar chunks
            logger.debug("Archivos temporales limpiados")
        except Exception as e:
            logger.warning(f"Error limpiando archivos temporales: {e}")
    
    return transcriptions


def process_folder(folder_name: str, video_paths: list[Path], rate_limiter: RateLimiter):
    """
    Procesa todos los videos de una carpeta y genera transcripción unificada.
    
    Args:
        folder_name: Nombre de la carpeta
        video_paths: Lista de rutas a videos en la carpeta
        rate_limiter: Instancia de RateLimiter
    """
    logger.info(f"\n{'#'*80}")
    logger.info(f"# PROCESANDO CARPETA: {folder_name}")
    logger.info(f"# Total de videos: {len(video_paths)}")
    logger.info(f"{'#'*80}\n")
    
    # Crear carpeta temporal para esta carpeta
    temp_folder = TEMP_DIR / folder_name
    temp_folder.mkdir(parents=True, exist_ok=True)
    
    all_transcriptions = []
    video_names = []
    
    # Procesar cada video
    for video_idx, video_path in enumerate(video_paths, 1):
        logger.info(f"\n>>> Video {video_idx}/{len(video_paths)}: {video_path.name}")
        
        try:
            transcriptions = process_video(video_path, temp_folder, rate_limiter)
            
            # Combinar transcripciones de chunks del mismo video
            if len(transcriptions) == 1:
                full_transcription = transcriptions[0]
            else:
                full_transcription = "\n\n[--- CONTINUACIÓN ---]\n\n".join(transcriptions)
            
            # Guardar transcripción del video completo
            video_trans_path = temp_folder / f"{video_path.stem}_full_transcription.txt"
            save_transcription(full_transcription, str(video_trans_path))
            
            all_transcriptions.append(str(video_trans_path))
            video_names.append(video_path.name)
            
            logger.info(f"OK Video {video_path.name} procesado exitosamente")
            
        except Exception as e:
            logger.error(f"ERROR Error procesando video {video_path.name}: {e}")
            # Crear archivo de error
            error_path = temp_folder / f"{video_path.stem}_ERROR.txt"
            error_message = f"ERROR PROCESANDO VIDEO: {video_path.name}\n\nError: {str(e)}\n\nTimestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            save_transcription(error_message, str(error_path))
            all_transcriptions.append(str(error_path))
            video_names.append(f"{video_path.name} (ERROR)")
    
    # Fusionar todas las transcripciones de la carpeta
    output_path = OUTPUT_DIR / f"{folder_name}_transcription.txt"
    logger.info(f"\n>>> Fusionando transcripciones en archivo final...")
    merge_transcriptions(all_transcriptions, str(output_path), video_names)
    
    logger.info(f"\nOK OK OK Carpeta '{folder_name}' completada OK OK OK")
    logger.info(f"Transcripción guardada en: {output_path}\n")


def main():
    """Función principal del programa."""
    start_time = time.time()
    
    logger.info("="*80)
    logger.info("BULK TRANSCRIBER - Iniciando proceso")
    logger.info("="*80)
    
    # Configurar Gemini API
    logger.info("Configurando Gemini API...")
    client = genai.Client(api_key=GOOGLE_API_KEY)
    
    # Probar conexión con Gemini
    if not test_gemini_connection():
        logger.error("No se pudo conectar con Gemini API. Verificar API key y conexión.")
        sys.exit(1)
    
    # Crear rate limiter
    rate_limiter = RateLimiter()
    logger.info(f"Rate limiter inicializado: {rate_limiter}")
    
    # Buscar videos
    logger.info("\nBuscando videos...")
    videos_by_folder = find_videos()
    
    if not videos_by_folder:
        logger.error("No se encontraron videos para procesar")
        logger.error(f"Asegúrate de colocar videos en: {VIDEOS_DIR}")
        logger.error("Estructura esperada: videos/carpeta_nombre/video.mp4")
        return
    
    total_folders = len(videos_by_folder)
    total_videos = sum(len(videos) for videos in videos_by_folder.values())
    
    logger.info(f"\nResumen:")
    logger.info(f"- Carpetas encontradas: {total_folders}")
    logger.info(f"- Videos totales: {total_videos}")
    
    # Mostrar estructura encontrada
    for folder_name, video_paths in videos_by_folder.items():
        logger.info(f"  {folder_name}: {len(video_paths)} video(s)")
        for video_path in video_paths:
            file_size_gb = video_path.stat().st_size / (1024**3)
            logger.info(f"    - {video_path.name} ({file_size_gb:.2f} GB)")
    
    # Procesar cada carpeta
    processed_folders = []
    for idx, (folder_name, video_paths) in enumerate(videos_by_folder.items(), 1):
        logger.info(f"\n\n{'='*80}")
        logger.info(f"CARPETA {idx}/{total_folders}")
        logger.info(f"{'='*80}")
        
        try:
            process_folder(folder_name, video_paths, rate_limiter)
            processed_folders.append(folder_name)
        except Exception as e:
            logger.error(f"Error crítico procesando carpeta '{folder_name}': {e}")
            continue
    
    # Reporte final
    elapsed_time = time.time() - start_time
    hours, remainder = divmod(elapsed_time, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    logger.info("\n\n" + "="*80)
    logger.info("PROCESO COMPLETADO")
    logger.info("="*80)
    logger.info(f"Tiempo total: {int(hours)}h {int(minutes)}m {int(seconds)}s")
    logger.info(f"Carpetas procesadas: {len(processed_folders)}/{total_folders}")
    logger.info(f"Videos procesados: {total_videos}")
    logger.info(f"Archivos de salida en: {OUTPUT_DIR}")
    
    # Mostrar archivos generados
    output_files = list(OUTPUT_DIR.glob("*.txt"))
    if output_files:
        logger.info(f"\nArchivos generados:")
        for output_file in output_files:
            file_size_kb = output_file.stat().st_size / 1024
            logger.info(f"  - {output_file.name} ({file_size_kb:.1f} KB)")
    
    logger.info("="*80)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.warning("\n\nProceso interrumpido por el usuario")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n\nError fatal: {e}", exc_info=True)
        sys.exit(1)