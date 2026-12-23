# Globo de Cámaras

Globo terráqueo giratorio en CMD que abre cámaras públicas al azar en una página web propia. Hecho en Python.

## Funciones

- Tierra girando en la consola
- Cámara al azar de cualquier parte del mundo
- Opciones de bosques y centros de ciudades
- Animación al buscar una cámara
- Advertencia de uso al iniciar

## Requisitos

- Windows y Python 3
- Una clave gratis de Webcams API: https://api.windy.com/keys

## Cómo usarlo

```
pip install windows-curses
python globo_camaras_6.0.py
```

La primera vez, el programa pide tu clave y la guarda en `windy_clave.txt`. No subas ese archivo a GitHub.

## Controles

| Tecla | Acción |
|---|---|
| S | Aceptar la advertencia |
| Enter o clic en el mundo | Cámara al azar |
| B | Bosque |
| C | Centro de ciudad |
| Flechas | Girar el globo |
| Espacio | Pausar |
| Q | Salir |

## Advertencia

Este programa solo muestra cámaras públicas. Entrar a cámaras privadas sin permiso es un delito. No lo uses para vigilar, seguir o grabar personas.

Las cámaras son proporcionadas por [windy.com](https://www.windy.com/webcams).
