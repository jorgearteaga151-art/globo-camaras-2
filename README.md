# Globo de Cámaras

Globo terráqueo giratorio en CMD que abre cámaras públicas al azar. Hecho en Python.

## Cómo usarlo

Necesitas Python 3 y una clave gratis de Webcams API: https://api.windy.com/keys

Pulsa **Code** > **Download ZIP**, extrae el archivo y entra en la carpeta con `cd`.

### Windows
```
cd "%USERPROFILE%\Downloads\globo-camaras-main"
pip install windows-curses
python globo_camaras_7.0.py
```

### Linux y macOS
```
cd ~/Downloads/globo-camaras-main
python3 globo_camaras_7.0.py
```

Ejecútalo en la terminal, no en IDLE.

## Controles

- S: aceptar la advertencia
- Enter o clic en el mundo: cámara al azar
- B: bosque
- C: centro de ciudad
- Flechas: girar
- Espacio: pausar
- Q: salir

## Advertencia

Solo cámaras públicas. No lo uses para vigilar, seguir o grabar personas.

Cámaras proporcionadas por windy.com.
