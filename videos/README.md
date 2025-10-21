# Carpeta de Videos

Coloca tus videos aquí organizados en carpetas.

## Estructura

```
videos/
├── nombre-carpeta-1/
│   ├── video1.mp4
│   └── video2.mp4
└── nombre-carpeta-2/
    └── video.mp4
```

## Reglas

1. **Cada carpeta** dentro de `videos/` se procesa como un grupo
2. **Múltiples videos** en la misma carpeta se fusionan en una transcripción única
3. **Nombres válidos**: Sin caracteres especiales, preferiblemente usar guiones o guiones bajos
4. **Formatos soportados**: MP4 (se convertirán automáticamente a MP3)

## Ejemplos

### Caso 1: Un video por carpeta
```
videos/
├── clase-01/
│   └── clase01.mp4
└── clase-02/
    └── clase02.mp4
```
**Resultado:**
- `output/clase-01_transcription.txt`
- `output/clase-02_transcription.txt`

### Caso 2: Múltiples videos en una carpeta
```
videos/
└── curso-completo/
    ├── parte1.mp4
    ├── parte2.mp4
    └── parte3.mp4
```
**Resultado:**
- `output/curso-completo_transcription.txt` (con las 3 transcripciones fusionadas)

## Notas

- Los videos pueden ser de cualquier tamaño (el sistema los dividirá automáticamente)
- Asegúrate de tener suficiente espacio en disco para archivos temporales
- Los archivos temporales se guardan en `temp/` y pueden ser eliminados después
