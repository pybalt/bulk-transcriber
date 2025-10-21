"""
Script de prueba básica del sistema bulk-transcriber.
Verifica que todos los módulos funcionen correctamente.
"""

import sys
from pathlib import Path

def test_imports():
    """Test 1: Verificando imports."""
    print("Test 1: Verificando imports...")
    try:
        from src import config, converter, splitter, transcriber, merger, rate_limiter, main
        print("OK Todos los módulos importan correctamente")
        return True
    except ImportError as e:
        print(f"ERROR Error de import: {e}")
        return False

def test_structure():
    """Test 2: Verificando estructura de carpetas."""
    print("\nTest 2: Verificando estructura...")
    required_dirs = ['videos', 'temp', 'output', 'src']
    all_exist = True
    
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(f"OK Carpeta '{dir_name}' existe")
        else:
            print(f"ERROR Carpeta '{dir_name}' no existe")
            all_exist = False
    
    return all_exist

def test_config():
    """Test 3: Verificando configuración."""
    print("\nTest 3: Verificando configuración...")
    try:
        from src.config import GOOGLE_API_KEY, VIDEOS_DIR, TEMP_DIR, OUTPUT_DIR
        
        # Verificar rutas
        if VIDEOS_DIR.exists():
            print("OK Carpeta de videos configurada correctamente")
        else:
            print("ERROR Carpeta de videos no existe")
            return False
        
        if TEMP_DIR.exists():
            print("OK Carpeta temporal configurada correctamente")
        else:
            print("ERROR Carpeta temporal no existe")
            return False
        
        if OUTPUT_DIR.exists():
            print("OK Carpeta de salida configurada correctamente")
        else:
            print("ERROR Carpeta de salida no existe")
            return False
        
        # Verificar API key
        if GOOGLE_API_KEY and GOOGLE_API_KEY != "your_api_key_here":
            print("OK API Key configurada")
        else:
            print("WARNING API Key no configurada (necesaria para transcribir)")
            print("  Crear archivo .env con GOOGLE_API_KEY")
        
        return True
    except Exception as e:
        print(f"ERROR Error de configuración: {e}")
        return False

def test_rate_limiter():
    """Test 4: Verificando Rate Limiter."""
    print("\nTest 4: Verificando Rate Limiter...")
    try:
        from src.rate_limiter import RateLimiter
        limiter = RateLimiter()
        
        if limiter.can_make_request():
            print("OK Rate Limiter funcional")
        else:
            print("ERROR Rate Limiter con problemas")
            return False
        
        # Probar métodos básicos
        status = limiter.get_status()
        if isinstance(status, dict) and 'requests_last_minute' in status:
            print("OK Rate Limiter métodos funcionando")
        else:
            print("ERROR Rate Limiter métodos con problemas")
            return False
        
        return True
    except Exception as e:
        print(f"ERROR Error en Rate Limiter: {e}")
        return False

def test_converter():
    """Test 5: Verificando Converter."""
    print("\nTest 5: Verificando Converter...")
    try:
        from src.converter import validate_video_file, estimate_conversion_time
        
        # Probar función de validación
        result = validate_video_file("nonexistent.mp4")
        if result == False:
            print("OK Validación de archivos funcionando")
        else:
            print("ERROR Validación de archivos con problemas")
            return False
        
        # Probar estimación de tiempo
        time_estimate = estimate_conversion_time(1.0)  # 1 GB
        if isinstance(time_estimate, float) and time_estimate > 0:
            print("OK Estimación de tiempo funcionando")
        else:
            print("ERROR Estimación de tiempo con problemas")
            return False
        
        return True
    except Exception as e:
        print(f"ERROR Error en Converter: {e}")
        return False

def test_splitter():
    """Test 6: Verificando Splitter."""
    print("\nTest 6: Verificando Splitter...")
    try:
        from src.splitter import estimate_chunk_count
        
        # Probar estimación de chunks
        chunks = estimate_chunk_count(3600)  # 1 hora
        if isinstance(chunks, int) and chunks > 0:
            print("OK Estimación de chunks funcionando")
        else:
            print("ERROR Estimación de chunks con problemas")
            return False
        
        return True
    except Exception as e:
        print(f"ERROR Error en Splitter: {e}")
        return False

def test_merger():
    """Test 7: Verificando Merger."""
    print("\nTest 7: Verificando Merger...")
    try:
        from src.merger import validate_transcription_file
        
        # Probar validación de archivos de transcripción
        result = validate_transcription_file("nonexistent.txt")
        if result == False:
            print("OK Validación de transcripciones funcionando")
        else:
            print("ERROR Validación de transcripciones con problemas")
            return False
        
        return True
    except Exception as e:
        print(f"ERROR Error en Merger: {e}")
        return False

def test_transcriber():
    """Test 8: Verificando Transcriber."""
    print("\nTest 8: Verificando Transcriber...")
    try:
        from src.transcriber import test_gemini_connection, estimate_transcription_time
        
        # Probar estimación de tiempo
        time_estimate = estimate_transcription_time(10.0)  # 10 MB
        if isinstance(time_estimate, float) and time_estimate > 0:
            print("OK Estimación de transcripción funcionando")
        else:
            print("ERROR Estimación de transcripción con problemas")
            return False
        
        # Probar conexión con Gemini (solo si API key está configurada)
        from src.config import GOOGLE_API_KEY
        if GOOGLE_API_KEY and GOOGLE_API_KEY != "your_api_key_here":
            print("Probando conexión con Gemini API...")
            if test_gemini_connection():
                print("OK Conexión con Gemini API exitosa")
            else:
                print("WARNING Conexión con Gemini API falló (verificar API key)")
        else:
            print("WARNING Saltando prueba de Gemini API (API key no configurada)")
        
        return True
    except Exception as e:
        print(f"ERROR Error en Transcriber: {e}")
        return False

def test_main():
    """Test 9: Verificando Main."""
    print("\nTest 9: Verificando Main...")
    try:
        from src.main import find_videos
        
        # Probar búsqueda de videos
        videos = find_videos()
        if isinstance(videos, dict):
            print("OK Búsqueda de videos funcionando")
            print(f"  Carpetas encontradas: {len(videos)}")
        else:
            print("ERROR Búsqueda de videos con problemas")
            return False
        
        return True
    except Exception as e:
        print(f"ERROR Error en Main: {e}")
        return False

def main():
    """Función principal de testing."""
    print("="*50)
    print("BULK TRANSCRIBER - PRUEBAS BÁSICAS")
    print("="*50)
    
    tests = [
        test_imports,
        test_structure,
        test_config,
        test_rate_limiter,
        test_converter,
        test_splitter,
        test_merger,
        test_transcriber,
        test_main
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"ERROR Error ejecutando test: {e}")
    
    print("\n" + "="*50)
    print("RESULTADOS DE PRUEBAS")
    print("="*50)
    print(f"Pruebas pasadas: {passed}/{total}")
    
    if passed == total:
        print("OK TODAS LAS PRUEBAS PASARON")
        print("El sistema está listo para usar")
    else:
        print("ERROR ALGUNAS PRUEBAS FALLARON")
        print("Revisar los errores arriba antes de usar el sistema")
    
    print("="*50)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
