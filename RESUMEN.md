# Volumen en cilíndricas — v1.1.0

Se actualizó el proyecto al esqueleto maestro v1.1.0 de Reox Lab (45,0 s
exactos), con logotipo circuito dorado v2 en cabecera y tarjeta final,
pastilla «Simulado con Python» bajo la cabecera, gancho animado desde el
fotograma 0, comparación de arcos, núcleo de código real de
`src/volumen/modelo.py`, siete refinamientos con gráfica de convergencia,
veredicto completo y música propia sintetizada CC0 1.0.

El [MP4 final](video/volumen-cilindricas-9x16-v110.mp4) se generó en
Skynet con `/home/rixuko/venvs/reoxlab-render`. Dura **45,000 s** y
contiene 1 350 fotogramas de 1080 × 1920 a 30 fps, codificados en H.264
(`yuv420p`). La pista instrumental AAC mono a 48 kHz dura 45,000 s, con
nivel medio −23,7 dBFS y pico −10,6 dBFS medidos con FFmpeg.

MD5 · `45216c52e0ef9b0934fefc567b21620e`

## Verificación

`pytest` terminó con **29 pruebas aprobadas** (11 del modelo matemático,
16 del render/esqueleto maestro/audio CC0 y 2 de secuencias y metadatos
del MP4 final). Se extrajeron y revisaron fotogramas del MP4 en `t=0`,
`t=5`, `t=11`, `t=16`, `t=22`, `t=32`, `t=39` y `t=43,5`.

## Refinamientos

Se tomaron los puntos al 30 % del intervalo radial y en el punto medio
de los intervalos angular y vertical. La tabla 1 muestra la convergencia
desde abajo hacia $3\pi/8\,\mathrm{m}^3$, aproximadamente
$1{,}1781\,\mathrm{m}^3$.

**Tabla 1.** Suma de Riemann calculada en Python para $f=1$.

| $n$ | Celdas | Suma (m³) |
|---:|---:|---:|
| 3 | 27 | 1,1257 |
| 4 | 64 | 1,1388 |
| 6 | 216 | 1,1519 |
| 8 | 512 | 1,1585 |
| 16 | 4 096 | 1,1683 |
| 24 | 13 824 | 1,1716 |
| 32 | 32 768 | 1,1732 |

## Música

Pista instrumental propia sintetizada en `render/video_pygame.py`
(`soundtrack()`, variante pulso rítmico a 48 kHz mono), dedicada al
dominio público bajo licencia **CC0 1.0 Universal**, sin mención ni pie
dentro del vídeo.
