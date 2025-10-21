#!/usr/bin/env python3
"""
Ejemplo de uso del sistema bulk-transcriber.
Este script muestra cómo usar el sistema paso a paso.
"""

import os
from pathlib import Path

def create_example_structure():
    """Crea una estructura de ejemplo para probar el sistema."""
    
    print("Creando estructura de ejemplo...")
    
    # Crear carpeta de ejemplo
    example_folder = Path("videos/ejemplo-clase")
    example_folder.mkdir(parents=True, exist_ok=True)
    
    # Crear archivo de ejemplo (vacío para demostración)
    example_video = example_folder / "clase-01.mp4"
    if not example_video.exists():
        with open(example_video, 'w') as f:
            f.write("# Este es un archivo de ejemplo\n")
            f.write("# Reemplaza este archivo con tu video real\n")
        print(f"Creado archivo de ejemplo: {example_video}")
    
    # Crear archivo .env de ejemplo
    env_file = Path(".env")
    if not env_file.exists():
        with open(env_file, 'w') as f:
            f.write("# Google Gemini API Key\n")
            f.write("# Obtener en: https://makersuite.google.com/app/apikey\n")
            f.write("GOOGLE_API_KEY=your_api_key_here\n")
        print(f"Creado archivo de configuración: {env_file}")
    
    print("\nEstructura creada:")
    print("videos/")
    print("+-- ejemplo-clase/")
    print("    +-- clase-01.mp4")
    print("\nPara usar el sistema:")
    print("1. Instalar FFmpeg")
    print("2. Configurar GOOGLE_API_KEY en .env")
    print("3. Reemplazar clase-01.mp4 con tu video real")
    print("4. Ejecutar: python src/main.py")

def show_system_info():
    """Muestra información del sistema."""
    
    print("="*60)
    print("BULK TRANSCRIBER - Información del Sistema")
    print("="*60)
    
    # Verificar estructura
    required_dirs = ['videos', 'temp', 'output', 'src']
    print("\nEstructura de directorios:")
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(f"OK {dir_name}/")
        else:
            print(f"ERROR {dir_name}/ (faltante)")
    
    # Verificar archivos de configuración
    print("\nArchivos de configuración:")
    config_files = ['.env', 'requirements.txt', 'README.md']
    for file_name in config_files:
        if Path(file_name).exists():
            print(f"OK {file_name}")
        else:
            print(f"ERROR {file_name} (faltante)")
    
    # Verificar módulos Python
    print("\nMódulos Python:")
    try:
        import src.config
        print("OK src.config")
    except:
        print("ERROR src.config")
    
    try:
        import src.rate_limiter
        print("OK src.rate_limiter")
    except:
        print("ERROR src.rate_limiter")
    
    try:
        import src.merger
        print("OK src.merger")
    except:
        print("ERROR src.merger")
    
    try:
        import src.transcriber
        print("OK src.transcriber")
    except:
        print("ERROR src.transcriber")
    
    # Verificar dependencias
    print("\nDependencias:")
    dependencies = ['google.generativeai', 'python-dotenv', 'pydub', 'tqdm']
    for dep in dependencies:
        try:
            __import__(dep)
            print(f"OK {dep}")
        except:
            print(f"ERROR {dep}")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    show_system_info()
    print("\n¿Crear estructura de ejemplo? (y/n): ", end="")
    
    # Para automatización, crear la estructura directamente
    create_example_structure()
