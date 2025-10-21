"""
Integración con Google Gemini Flash API para transcripción de audio.
"""

from google import genai
import time
import logging
from pathlib import Path
from config import (
    GOOGLE_API_KEY,
    GEMINI_MODEL,
    MAX_RETRIES,
    RETRY_BASE_DELAY,
    RETRY_MAX_DELAY,
    TOKENS_PER_SECOND
)

logger = logging.getLogger(__name__)

# Configurar Gemini API
client = genai.Client(api_key=GOOGLE_API_KEY)


def transcribe_audio_file(audio_path: str, rate_limiter) -> str:
    """
    Transcribe un archivo de audio usando Gemini Flash API.
    
    Args:
        audio_path: Ruta al archivo de audio MP3
        rate_limiter: Instancia de RateLimiter para controlar tasa
        
    Returns:
        str: Texto transcrito
    """
    logger.info(f"Iniciando transcripción de: {Path(audio_path).name}")
    
    # Verificar que el archivo existe
    audio_file = Path(audio_path)
    if not audio_file.exists():
        raise FileNotFoundError(f"Archivo de audio no encontrado: {audio_path}")
    
    # Obtener información del archivo
    file_size_mb = audio_file.stat().st_size / (1024**2)
    logger.info(f"Tamaño del archivo: {file_size_mb:.1f} MB")
    
    # Estimar tokens basado en tamaño del archivo
    estimated_tokens = int(file_size_mb * 1920)
    logger.debug(f"Tokens estimados: {estimated_tokens:,}")
    
    # Intentar transcripción con reintentos
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(f"Intento {attempt + 1}/{MAX_RETRIES} de transcripción")
            
            # Subir archivo a Gemini
            logger.info("Subiendo archivo a Gemini...")
            uploaded_file = client.files.upload(file=audio_path)
            
            # Esperar a que se procese el archivo
            logger.info("Esperando procesamiento del archivo...")
            while uploaded_file.state.name == "PROCESSING":
                logger.debug("Archivo en procesamiento...")
                time.sleep(5)
                uploaded_file = client.files.get(uploaded_file.name)
            
            # Verificar estado del archivo
            if uploaded_file.state.name == "FAILED":
                raise Exception("El archivo falló al procesarse en Gemini")
            
            logger.info("Archivo procesado exitosamente")
            
            # Verificar rate limits antes de hacer request
            if not rate_limiter.can_make_request():
                raise Exception("Límite diario de requests alcanzado")
            
            rate_limiter.wait_if_needed()
            
            # Crear prompt
            prompt = """Transcribe el siguiente audio de manera precisa y completa.

Instrucciones:
- Transcribe todo el contenido hablado
- Mantén la puntuación apropiada
- Si hay múltiples hablantes, indica los cambios
- Si hay partes inaudibles, indica [inaudible]
- No agregues comentarios ni interpretaciones
- Mantén el formato de texto limpio y legible

Audio:"""
            
            # Generar transcripción
            logger.info("Generando transcripción...")
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=[prompt, uploaded_file]
            )
            
            # Verificar que la respuesta es válida
            if not response.text:
                raise Exception("La API no devolvió texto de transcripción")
            
            # Registrar uso de tokens
            rate_limiter.record_request(estimated_tokens)
            
            # Limpiar archivo subido
            try:
                client.files.delete(name=uploaded_file.name)
                logger.debug("Archivo temporal eliminado de Gemini")
            except Exception as e:
                logger.warning(f"No se pudo eliminar archivo temporal: {e}")
            
            # Limpiar texto de transcripción
            transcription_text = response.text.strip()
            
            logger.info("Transcripción completada exitosamente")
            logger.info(f"Longitud de transcripción: {len(transcription_text)} caracteres")
            
            return transcription_text
        
        except Exception as e:
            logger.error(f"Error en intento {attempt + 1}: {e}")
            
            # Limpiar archivo subido en caso de error
            try:
                if 'uploaded_file' in locals():
                    client.files.delete(name=uploaded_file.name)
            except:
                pass
            
            # Si es el último intento, lanzar excepción
            if attempt == MAX_RETRIES - 1:
                logger.error(f"Fallo transcripción después de {MAX_RETRIES} intentos")
                raise Exception(f"Fallo transcripción después de {MAX_RETRIES} intentos: {e}")
            
            # Calcular tiempo de espera para siguiente intento
            wait_time = min(RETRY_BASE_DELAY * (2 ** attempt), RETRY_MAX_DELAY)
            logger.info(f"Reintentando en {wait_time} segundos...")
            time.sleep(wait_time)


def save_transcription(transcription_text: str, output_path: str):
    """
    Guarda una transcripción en un archivo.
    
    Args:
        transcription_text: Texto de la transcripción
        output_path: Ruta donde guardar el archivo
    """
    try:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(transcription_text)
        
        file_size_kb = output_file.stat().st_size / 1024
        logger.info(f"Transcripción guardada: {output_path} ({file_size_kb:.1f} KB)")
        
    except Exception as e:
        logger.error(f"Error guardando transcripción: {e}")
        raise


def estimate_transcription_time(file_size_mb: float) -> float:
    """
    Estima el tiempo de transcripción basado en el tamaño del archivo.
    
    Args:
        file_size_mb: Tamaño del archivo en MB
        
    Returns:
        float: Tiempo estimado en minutos
    """
    # Estimación basada en experiencia: ~1-2 minutos por MB
    base_time_per_mb = 1.5  # minutos
    return file_size_mb * base_time_per_mb


def test_gemini_connection() -> bool:
    """
    Prueba la conexión con Gemini API.
    
    Returns:
        bool: True si la conexión es exitosa, False en caso contrario
    """
    try:
        logger.info("Probando conexión con Gemini API...")
        
        # Hacer una request simple
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents="Hola, ¿puedes responder con 'OK'?"
        )
        
        if response.text and "OK" in response.text:
            logger.info("Conexión con Gemini API exitosa")
            return True
        else:
            logger.error("Respuesta inesperada de Gemini API")
            return False
            
    except Exception as e:
        logger.error(f"Error probando conexión con Gemini API: {e}")
        return False