# ESPECIFICACIÓN — volumen-cilindricas v1.0.0 (Reox Lab)

Construye en este directorio (/home/rixuko/volumen-cilindricas) la versión
Reox Lab del reel de @matheorems «Why does the volume element in
cylindrical coordinates carry an extra r?». Eres ChatGPT (Codex).
Trabaja en una sola pasada completa: código, tests, render del vídeo,
docs y nota. NO hagas operaciones git (ni init, ni commit, ni push):
el coordinador se encarga del repo. NO instales paquetes: usa el
venv /home/rixuko/venvs/wifi-es-luz/bin/python (pygame 2.6.1,
matplotlib, numpy, numba, Python 3.11). Corre los renders con
nice -n 19 para no estorbar otras cargas de Magi.

## 1. El original (referencia, NO copiar su texto en inglés)

Vídeo ~20 s en bucle, fondo oscuro, estilo Manim/LaTeX, sin narración,
vals de piano con derechos (NOSOTROS NO LO USAMOS). Estructura:
(1) título escribiéndose; (2) cuña cilíndrica azul translúcida con ejes
x, y, z, marcas a, b, α, β, c, d y sector rojo/rosado en el plano xy;
(3) partición en cajitas curvas, una destacada en blanco con punto
muestra (r*, θ*, z*) y fórmula B_ijk = [r_{i-1}, r_i] × [θ_{j-1}, θ_j]
× [z_{k-1}, z_k]; (4) cajita aislada amplificada con aristas Δr, r*Δθ,
Δz y ΔV ≈ r* Δr Δθ Δz; (5) suma de Riemann → ∭ f dV =
∫_α^β ∫_a^b ∫_c^d f(r, θ, z) r dz dr dθ; (6) ejemplo f = 1,
1 ≤ r ≤ 2, π/6 ≤ θ ≤ 5π/12, 1 ≤ z ≤ 2, resultado 3π/8 ≈ 1,1781.

## 2. Las matemáticas (verifícalas en Python, no las copies a ciegas)

- Volumen exacto para f = 1: V = ½(β−α)(b²−a²)(d−c). Con α=π/6,
  β=5π/12, a=1, b=2, c=1, d=2: V = ½·(π/4)·3·1 = 3π/8 =
  1,1780972450961724.
- Sumas de Riemann del original (valores leídos de su vídeo): n=3
  (27 cajitas) → 1,1257; n=32 (32768 cajitas) → 1,1732. Los valores
  intermedios NO se pudieron leer: CALCÚLALOS tú en Python.
- Regla de muestreo candidata: punto muestra en r*_i = r_{i-1} +
  0,3·Δr (interior de la cajita, no el punto medio). Comprueba en
  Python que reproduce 1,1257 en n=3 y 1,1732 en n=32 con 4 decimales.
  Si otra regla también reproduce ambos valores, puedes usarla, pero
  DOCUMENTA la regla elegida en docs/modelo.md y úsala en todos los
  cálculos y en el vídeo. Con la regla candidata, la suma para f=1 es
  (1,5 − 0,2/n)·(π/4); comprueba que tus cálculos coinciden.
- Refinamientos a mostrar: n = 3, 4, 6, 8, 16, 24, 32 (n³ cajitas).

## 3. El vídeo (1080×1920 vertical, 30 fps, 40–50 s, en ESPAÑOL)

Escenas (tiempos orientativos, total ~46 s):
- 0–3 s: título «¿Por qué la r extra?» + subtítulo «El volumen en
  coordenadas cilíndricas» + @reoxlab.
- 3–11 s: la cuña cilíndrica 3D (a=1, b=2, α=π/6, β=5π/12, c=1, d=2),
  sector rojo en el plano xy, ejes x, y, z rotulados, giro lento.
- 11–19 s: partición en 27 cajitas curvas (3×3×3), una destacada en
  blanco con el punto muestra (r*, θ*, z*) y la fórmula de B_ijk.
- 19–27 s: cajita aislada amplificada con sus tres aristas rotuladas
  (Δr, r*Δθ, Δz) y ΔV ≈ r* Δr Δθ Δz. LA IDEA CLAVE en pantalla:
  «El arco mide r*Δθ: ahí nace la r extra».
- 27–36 s: suma de Riemann convergiendo: tabla animada con los 7
  refinamientos (n=3…32) acercándose a 3π/8, y la integral triple.
- 36–43 s: ejemplo f = 1 con los datos (1 ≤ r ≤ 2, π/6 ≤ θ ≤ 5π/12,
  1 ≤ z ≤ 2) y el resultado 3π/8 ≈ 1,1781.
- 43–46 s: tarjeta de suscripción SOLO al final: fondo vino, lema
  «Ciencia y tecnología sin humo», @reoxlab. Sin voz genérica.

Diseño: fondo carbón #131315 (como el original, pero con marca Reox
Lab), vino #80001E, dorado #CCA757, Montserrat
(/home/rixuko/.fonts/Montserrat-Variable.ttf). Música de fondo:
assets/heroic-age.mp3 («Heroic Age» de Kevin MacLeod, CC-BY 3.0),
acreditada en pantalla al final y en el README. Todo el texto en
pantalla EN ESPAÑOL (el original está en inglés). Sin narración.

Técnica: sigue el patrón del proyecto hermano
/home/rixuko/diferencial-total (léelo: renderiza el 3D con matplotlib
mplot3d y compón con pygame a 30 fps; mira su render/video_pygame.py
y su scripts/render_todo.sh). Puedes reutilizar ideas, NO copies su
código tal cual: escribe el tuyo para este proyecto.

## 4. Estructura del repo (igual que diferencial-total)

- pyproject.toml (name "volumen-cilindricas", version "1.0.0")
- src/volumen/ (modelo: partición, sumas de Riemann, volumen exacto)
- render/video_pygame.py (composición del vídeo)
- tests/test_modelo.py, tests/test_render.py, tests/test_videos.py
- scripts/render_todo.sh (tests + render + tests del vídeo, con nice 19)
- assets/heroic-age.mp3 (ya copiado), docs/modelo.md, README.md,
  video/volumen-cilindricas-v010-9x16.mp4 (el mp4 final va en video/,
  NO en out/), out/ (intermedios)

## 5. Tests exigidos (todos en verde antes de terminar)

- test_modelo.py: volumen exacto 3π/8 contra la fórmula cerrada;
  sumas de Riemann para n=3, 4, 6, 8, 16, 24, 32 contra valores
  calculados de forma independiente en el test (no contra constantes
  copiadas del código); anclas 1,1257 (n=3) y 1,1732 (n=32) con
  tolerancia 1e-4; convergencia monótona hacia 3π/8; la regla de
  muestreo documentada se cumple.
- test_render.py: existen los fotogramas 3D de cada escena, las
  fórmulas y los rótulos.
- test_videos.py: duración 40–50 s, resolución 1080×1920, 30 fps,
  audio presente (música), códec h264 + AAC.

## 6. Documentación

- docs/modelo.md: la idea (la r es la longitud del arco r*Δθ), la
  regla de muestreo con su justificación y verificación, la tabla de
  refinamiento con las sumas, el ejemplo numérico, y las diferencias
  con el original (español, música libre, diseño Reox Lab).
- README.md: qué es, la mejora respecto al original, el vídeo con
  sus datos, cómo se hizo, cómo reproducir (bash scripts/render_todo.sh),
  verificación, crédito de la música.
- Nota Obsidian: escribe Proyectos/volumen-cilindricas/Volumen en
  cilíndricas — v1.0.0.md en el baúl /home/reox/reoxlab/ReoxLab/Notas/
  (resumen, números, qué cambió respecto al original).
- docs/texto-publicacion.md: texto de publicación en español con los
  números (el coordinador lo copiará a su sitio; NO publiques nada).

## 7. REGLAS DURAS (sin excepciones)

- TODO el texto producido (vídeo, docs, nota) en español y sistema
  métrico. Nada en inglés en pantalla.
- TODA función con docstring en español: qué hace, parámetros, qué
  devuelve y lo no obvio (supuestos, unidades, casos límite).
- NO uses Argon ni Opus 5.5 (no aplica a ti, pero no los invoques).
- Render e imágenes siempre en Magi, nunca en otra máquina.
- NO publiques nada en redes ni toques cuentas.
- Al terminar, deja un resumen en este directorio (RESUMEN.md): qué
  se hizo, tests, md5 y duración del vídeo, tabla de refinamiento
  con las sumas calculadas, y cualquier caveat.
