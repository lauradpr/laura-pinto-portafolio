# Plantilla de stories · NYS Inmobiliarios

Diseño "Galería flotante": el video horizontal de la propiedad flota con movimiento 3D sobre fondo crema, con tipografía Poppins y el rojo NYS. Sale en formato vertical 1080x1920 y sirve para Reels, TikTok, YouTube Shorts, Facebook y WhatsApp. Todo el texto queda dentro de la zona segura de esas apps.

## Qué hay en esta carpeta
- `crear_story.py`: crea el video a partir de un archivo de datos.
- `propiedades/marly.json`: ejemplo de archivo de datos. Copia este archivo para cada propiedad nueva.
- `fuentes/`: Poppins (licencia libre OFL).
- `recursos/`: íconos 3D del cierre y la música de fondo.
- `iconos.py` y `musica.py`: vuelven a generar los íconos y la música, por si quieres cambiarlos.
- Los logos se toman de la carpeta `img/` del portafolio.

## Cómo hacer el story de una propiedad nueva
1. Copia `propiedades/marly.json` con otro nombre, por ejemplo `propiedades/la-gaitana.json`.
2. Cambia los datos: título, precio, teléfono, etiquetas, características (área, cama, baño, patio), espacios y tomas.
   - `tomas`: el segundo del video original donde empieza cada toma, cuánto dura (en "tiempos" de 0,6 s: 4 = 2,4 s) y a qué espacio corresponde.
   - `recorte_ffmpeg`: úsalo solo si el video horizontal viene dentro de un marco vertical. Si el video es horizontal normal, borra esa línea.
   - `video` y `salida`: la ruta del video original y el nombre del video final.
3. Corre: `python3 crear_story.py propiedades/la-gaitana.json`

Necesitas Python 3 (con Pillow y numpy) y ffmpeg. También puedes pedirle a Claude que lo haga: solo pásale el video original y los datos.
