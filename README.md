# ¿Por qué la r extra?

Reox Lab v1.0.0 muestra cómo aparece el factor $r$ en el elemento de
volumen en coordenadas cilíndricas. Se parte de una cuña, se divide en
27 cajitas curvas y se aísla una de ellas para medir el arco de radio
$r^*$, cuya longitud es $r^*\Delta\theta$. La adaptación del reel de
@matheorems incorpora siete refinamientos verificados, explicita el
muestreo y usa rótulos en español y música libre.

[Vídeo vertical](video/volumen-cilindricas-v010-9x16.mp4) · 46 s ·
1080 × 1920 · 30 fotogramas por segundo · H.264 y AAC. Se integra $f=1$
en la cuña de radios y alturas entre 1 y 2 m y ángulos entre $\pi/6$ y
$5\pi/12$. Se obtiene $3\pi/8\,\mathrm{m}^3\approx1{,}1781\,\mathrm{m}^3$.

## Reproducción

Se generan los paneles tridimensionales con Matplotlib y se compone el
vídeo con pygame y Montserrat. FFmpeg codifica la secuencia y mezcla
la pista instrumental. Los PNG intermedios se escriben en `out/` y
el MP4 en `video/`.

```bash
bash scripts/render_todo.sh
```

El script usa el entorno `/home/rixuko/venvs/wifi-es-luz/bin/python`
y la fuente `/home/rixuko/.fonts/Montserrat-Variable.ttf` en Magi. Se
requieren FFmpeg y FFprobe. Las pruebas verifican la cuadratura, las
escenas y la composición, así como duración, resolución, cadencia y
códecs del MP4. La regla radial y la tabla se documentan en
[el modelo](docs/modelo.md).

## Música

«Heroic Age», de Kevin MacLeod (Incompetech, ISRC USUAN1100848).
Se usa un extracto con ajustes de nivel y fundidos. El crédito de la
edición histórica se muestra como CC BY 3.0, según la referencia de
archivo de 2015. El catálogo actual del autor ofrece la pista bajo
CC BY 4.0. [Licencia CC BY 3.0](https://creativecommons.org/licenses/by/3.0/deed.es) ·
[Crédito de archivo](https://www.youtube.com/watch?v=kRGPOTkQpus) ·
[Ficha de Incompetech](https://www.incompetech.com/music/royalty-free/index.html?isrc=USUAN1100848)
