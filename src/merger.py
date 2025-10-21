"""
Fusión de múltiples transcripciones en un solo archivo.
"""

from pathlib import Path
from datetime import datetime
import logging
from config import OUTPUT_DIR

logger = logging.getLogger(__name__)


def merge_transcriptions(transcription_files: list[str], output_path: str, video_names: list[str] = None):
    """
    Fusiona múltiples archivos de transcripción en uno solo.
    
    Args:
        transcription_files: Lista de rutas a archivos de transcripción (txt)
        output_path: Ruta donde guardar la transcripción fusionada
        video_names: (Opcional) Nombres de videos para incluir como encabezados
    """
    if not transcription_files:
        logger.warning("No hay transcripciones para fusionar")
        return
    
    logger.info(f"Fusionando {len(transcription_files)} transcripciones en {output_path}")
    
    # Generar nombres de video si no se proporcionan
    if video_names is None:
        video_names = [f"Archivo {i+1}" for i in range(len(transcription_files))]
    
    # Asegurar que tenemos nombres para todos los archivos
    while len(video_names) < len(transcription_files):
        video_names.append(f"Archivo {len(video_names)+1}")
    
    # Crear directorio de salida si no existe
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(output_path, 'w', encoding='utf-8') as outfile:
            # Escribir encabezado del documento
            outfile.write("=" * 80 + "\n")
            outfile.write("TRANSCRIPCIÓN AUTOMATIZADA - BULK TRANSCRIBER\n")
            outfile.write("=" * 80 + "\n")
            outfile.write(f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            outfile.write(f"Total de archivos: {len(transcription_files)}\n")
            outfile.write("=" * 80 + "\n\n")
            
            # Procesar cada transcripción
            for idx, (trans_file, video_name) in enumerate(zip(transcription_files, video_names)):
                logger.debug(f"Procesando transcripción {idx+1}/{len(transcription_files)}: {video_name}")
                
                # Encabezado del video
                outfile.write("=" * 80 + "\n")
                outfile.write(f"VIDEO: {video_name}\n")
                outfile.write("=" * 80 + "\n\n")
                
                # Contenido de la transcripción
                try:
                    trans_path = Path(trans_file)
                    if not trans_path.exists():
                        logger.warning(f"Archivo de transcripción no encontrado: {trans_file}")
                        outfile.write(f"[ERROR: Archivo de transcripción no encontrado]\n")
                        continue
                    
                    with open(trans_file, 'r', encoding='utf-8') as infile:
                        content = infile.read().strip()
                        
                        if not content:
                            logger.warning(f"Transcripción vacía: {trans_file}")
                            outfile.write(f"[ADVERTENCIA: Transcripción vacía]\n")
                        else:
                            outfile.write(content)
                            
                except Exception as e:
                    logger.error(f"Error leyendo {trans_file}: {e}")
                    outfile.write(f"[ERROR: No se pudo leer la transcripción - {str(e)}]\n")
                
                # Separación entre videos
                outfile.write("\n\n\n")
            
            # Footer del documento
            outfile.write("=" * 80 + "\n")
            outfile.write("FIN DE TRANSCRIPCIÓN\n")
            outfile.write("=" * 80 + "\n")
            outfile.write(f"Total de videos transcritos: {len(transcription_files)}\n")
            outfile.write(f"Generado por: Bulk Transcriber\n")
            outfile.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            outfile.write("=" * 80 + "\n")
        
        logger.info(f"Transcripción fusionada guardada en: {output_path}")
        
        # Verificar que el archivo se creó correctamente
        if output_file.exists():
            file_size_kb = output_file.stat().st_size / 1024
            logger.info(f"Tamaño del archivo final: {file_size_kb:.1f} KB")
        
    except Exception as e:
        logger.error(f"Error fusionando transcripciones: {e}")
        raise


def validate_transcription_file(file_path: str) -> bool:
    """
    Valida que un archivo de transcripción sea válido.
    
    Args:
        file_path: Ruta al archivo de transcripción
        
    Returns:
        bool: True si el archivo es válido, False en caso contrario
    """
    try:
        trans_file = Path(file_path)
        
        # Verificar que existe
        if not trans_file.exists():
            logger.warning(f"Archivo de transcripción no encontrado: {file_path}")
            return False
        
        # Verificar que no esté vacío
        if trans_file.stat().st_size == 0:
            logger.warning(f"Archivo de transcripción vacío: {file_path}")
            return False
        
        # Verificar que se puede leer
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    logger.warning(f"Archivo de transcripción sin contenido: {file_path}")
                    return False
        except Exception as e:
            logger.warning(f"Error leyendo archivo {file_path}: {e}")
            return False
        
        logger.debug(f"Archivo de transcripción válido: {file_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error validando archivo de transcripción: {e}")
        return False