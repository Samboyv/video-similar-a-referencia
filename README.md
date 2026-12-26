# video-similar-a-referencia

Videos verticales para Facebook/Reels hechos con IA (Canva, ElevenLabs) y montados con ffmpeg/Python.

## Proyectos
- `metro/`: reel de terror "El último metro" (`build.py`).
- `telenovela/`: telenovelas de bebés.
  - `SERIE_*.md`, `PELICULA_*.md`: guiones y biblias de serie.
  - `pelicula/`: película "Corazón de Biberón" (`plan.py`, `video.py`, `audio.py`).
  - `carnal/`: serie "Mi Carnal, Mi Traición".
    - Capítulo 1: clips en `clips/`, sonidos y música en `audio/`. `mezcla.py` genera las pistas y `montaje_cap1.py` arma el capítulo.
    - Capítulo 2: todo está en `cap2/` y se arma con `cap2/montaje_cap2.py`.
  - `pagina_fb/`: foto de perfil, banner y textos de la página "Novelas Chiquitas MX".

## Fuera del repositorio
- Los videos finales (más de 100 MB) y los archivos intermedios de compilación (`build/`, `_tmp/`) no están aquí. Se regeneran con los scripts.
- Las claves no van en el código: la de ElevenLabs la inyecta el proxy del entorno.
