# ¿Por qué aparece una r extra?

Reox Lab v1.1.0 muestra cómo aparece el factor $r$ en el elemento de
volumen en coordenadas cilíndricas. Se parte de una cuña en movimiento,
se compara el arco $r^*\Delta\theta$ a distintos radios, se divide en
27 cajitas curvas y se aísla una de ellas para medir $\Delta V \approx
r^*\Delta r\,\Delta\theta\,\Delta z$. Siete refinamientos verificados
convergen hacia el volumen exacto $3\pi/8\,\mathrm{m}^3 \approx
1{,}1781\,\mathrm{m}^3$.

[Vídeo vertical v1.1.0](video/volumen-cilindricas-9x16-v110.mp4) · 45,0 s ·
1080 × 1920 · 30 fotogramas por segundo · H.264 y AAC. Se integra $f=1$
en la cuña de radios y alturas entre 1 y 2 m y ángulos entre $\pi/6$ y
$5\pi/12$.

## Estructura del vídeo (45,0 s)

- **Gancho (0–3 s)**: cuña cilíndrica 3D girando desde el fotograma 0 con
  la pregunta «¿Por qué aparece una r extra?».
- **Referencia (3–10 s)**: dos arcos con la misma abertura $\Delta\theta$
  a radios distintos; el arco de radio $r^*$ mide $r^*\Delta\theta$.
- **Cambio (10–20 s)**: partición y cajita aislada de cerca con aristas
  $\Delta r$, $r^*\Delta\theta$, $\Delta z$ y crecimiento de $\Delta V$
  con el radio.
- **Núcleo técnico (20–24 s)**: fragmento fijo de 5 líneas reales de
  `src/volumen/modelo.py` (`suma_riemann()`) sobre la simulación activa.
- **Contraste (24–36 s)**: siete refinamientos ($n = 3, 4, 6, 8, 16, 24, 32$);
  27 cajitas → $1{,}1257\,\mathrm{m}^3$ frente a 32 768 cajitas → $1{,}1732\,\mathrm{m}^3$.
- **Veredicto (36–42 s)**: respuesta con la fórmula cerrada
  $V = \frac{1}{2}(\beta-\alpha)(b^2-a^2)(d-c) = 3\pi/8\,\mathrm{m}^3 \approx 1{,}1781\,\mathrm{m}^3$.
- **Tarjeta final (42–45 s)**: tarjeta vino `#80001E` con logo v2,
  `¡Suscríbete!`, `Ciencia y tecnología sin humo` y `@reoxlab`.

## Reproducción

Los paneles tridimensionales se generan con Matplotlib (`render/geometria.py`),
la composición 9:16 se realiza con `pygame`, `Pillow` y `Pygments`
(`render/video_pygame.py`) y FFmpeg codifica el vídeo H.264 y mezcla la
pista instrumental AAC. Los PNG intermedios se escriben en `out/` y el
MP4 final en `video/volumen-cilindricas-9x16-v110.mp4`.

```bash
bash scripts/render_todo.sh
```

El script usa el entorno de Skynet `/home/rixuko/venvs/reoxlab-render/bin/python`
y la fuente `/home/rixuko/.fonts/Montserrat-Variable.ttf`. Se requieren
`ffmpeg` y `ffprobe`. Las pruebas verifican la cuadratura, los rótulos,
el esqueleto maestro de 45 s, la ausencia de créditos en pantalla y los
metadatos del MP4. La regla radial y la tabla se documentan en
[el modelo](docs/modelo.md).

## Música

Música propia sintetizada en Python (`soundtrack()` en
`render/video_pygame.py`, variante pulso rítmico a 48 kHz mono),
dedicada al dominio público bajo licencia **CC0 1.0 Universal**.
