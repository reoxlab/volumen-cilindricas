# Volumen en cilíndricas — v1.0.0

Se completaron el modelo en Python, las siete escenas del reel en
español, la documentación matemática y el borrador para publicación.
La nota se escribió y cotejó en
`/home/reox/reoxlab/ReoxLab/Notas/Proyectos/volumen-cilindricas/Volumen en cilíndricas — v1.0.0.md`.

El [MP4 final](video/volumen-cilindricas-v010-9x16.mp4) se generó en
Magi con prioridad `nice -n 19`. Dura **46,000 s** y contiene
1 380 fotogramas de 1080 × 1920 a 30 fps, codificados en H.264.
La pista instrumental AAC dura 46,000 s. Su nivel medio es −20,1 dBFS
y su pico es −3,9 dBFS, medidos con FFmpeg.

MD5 · `f3f99b8a8c2780f39fbf1b85e1ee7e8c`

## Verificación

`bash scripts/render_todo.sh` terminó con **21 pruebas aprobadas**.
Se ejecutaron 19 pruebas del modelo y la composición antes del render
y dos del MP4 y los PNG generados al finalizar. Se revisaron las siete
escenas. Pytest mostró un aviso de obsolescencia de `pkg_resources`
emitido por pygame.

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

## Crédito musical

El cierre conserva el crédito CC BY 3.0 de la edición histórica de
«Heroic Age». El catálogo actual de Incompetech ofrece la pieza bajo
CC BY 4.0. El README enlaza ambas referencias.
