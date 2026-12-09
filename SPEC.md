# SPEC — volumen-cilindricas v1.1.0 (RE-RENDER, esqueleto maestro)

## Contexto

Re-render de `volumen-cilindricas` v1.0.0 a v1.1.0. La versión real
en el repo se confirma al clonar (la cola asume v1.0.0 → v1.1.0; si
el repo trae otra versión, el bump es la menor siguiente y se
reporta). Triaje de la v1.0.0 (fotogramas leídos t=0, t=22, t=39,
t=43,5 en la VM, 46,000000 s, 1080×1920, 30 fps, h264 + AAC, md5
f3f99b8a8c2780f39fbf1b85e1ee7e8c):

- **Portada estática de título en t=0** (fondo vino, «¿» grande,
  «El volumen en coordenadas cilíndricas», `@reoxlab`): sin
  fenómeno en movimiento, sin pregunta completa. Viola el
  esqueleto maestro: el gancho debe ser la cuña/cajita girando
  desde el fotograma 0 con la pregunta encima.
- **Cabecera solo texto «REOX LAB»** (sin gráfico del logo v2
  circuito dorado) en t=22 y t=39. Ahora: logo v2 gráfico junto
  a «REOX LAB» desde t=0.
- **Sin pastilla de herramienta en ningún fotograma**: no aparece
  «Simulado con …» ni bajo la cabecera ni en el pie. Ahora en
  pastilla bajo la cabecera (y ≈ 130–200, NUNCA en el pie).
  **Herramienta PENDIENTE en el texto de publicación**: verificar
  en el repo (probablemente Python/Matplotlib o Manim) y
  completar el crédito en el texto y en la pastilla; resolverla
  es condición de las guardas de los 3 crons (ver abajo).
- **Sin fragmento de código a mitad del vídeo**: t=22 es
  simulación pura (cajita 3D con r*·Δθ, Δr, Δz y
  ΔV ≈ r*·Δr·Δθ·Δz). El núcleo técnico 20–24 s debe llevar 1–6
  líneas reales del código, fijas, letra grande.
- **Duración 46,0 s**: debe quedar en **45,0 s exactos**.
- **Simulación sin llenar el cuadro**: en t=22 y t=39 la cajita /
  la cuña ocupan solo la zona central con mucho aire negro
  arriba y abajo. Ahora paneles grandes, sin aire vacío.
- **Tarjeta final casi conforme** (fondo vino a pantalla completa,
  lema «Ciencia y tecnología sin humo», `@reoxlab` dorado), pero
  con dos defectos: «Suscríbete» sin ¡! (debe ser
  «¡Suscríbete!») y un pie de música dentro del vídeo («Música ·
  «Heroic Age» — Kevin MacLeod, CC BY 3.0 · incompetech.com»)
  que debe DESAPARECER del vídeo (la mención de audio va solo
  en docs/texto, NUNCA como pie dentro del vídeo).
- **Números CONFORMES y NO cambian**: arco r*·Δθ; cuña
  1 ≤ r ≤ 2 m, π/6 ≤ θ ≤ 5π/12, 1 ≤ z ≤ 2 m, f = 1; 27 cajitas
  → 1,1257 m³; 32 768 cajitas → 1,1732 m³; exacto
  V = 3π/8 m³ ≈ 1,1781 m³; siete refinamientos n = 3, 4, 6, 8,
  16, 24, 32 por coordenada; punto muestra al 30 % del intervalo
  radial y en el punto medio de los intervalos angular y
  vertical. En t=39 el veredicto ya muestra V = 3π/8 m³ ≈
  1,1781 m³ con la fórmula V = ½(β − α)(b² − a²)(d − c).
- **Música**: el texto dice «Heroic Age» de Kevin MacLeod
  (CC BY 3.0). El re-render pasa a **música propia CC0
  sintetizada** (replicar `soundtrack()` de `pong-ia/render.py`,
  variante pulso rítmico, CC0 1.0) y corrige el pie en el cron y
  en el texto.
- **Sin leyenda de crédito** en vídeo ni en texto (verificado en
  los cuatro fotogramas y en el texto): no hay «Inspirado en…»
  ni autor. Se conserva así.
- **Sin #cfd**: correcto, no es vídeo de fluidos; el texto no lo
  lleva.

Los números medidos NO cambian. El texto de publicación se
conserva tal cual salvo la corrección de música (Heroic Age →
música propia CC0) y completar la herramienta de animación.
**Publica vie 5 feb 2027 19:00 CST en las 5 redes.**

Repo: `/home/rixuko/volumen-cilindricas` (rama `dev`, remoto
`origin` Gitea `fpena/volumen-cilindricas`). Entorno Skynet: venv
`/home/rixuko/venvs/reoxlab-render`. Logo v2:
`/home/rixuko/logo-v2.png`.

## Entrega

- Vídeo: `video/volumen-cilindricas-9x16-v110.mp4` (o
  `entrega/volumen-cilindricas-9x16-v110.mp4` según la estructura
  del repo), **45,0 s exactos**, 1080×1920, 30 fps, h264, **con
  pista de audio real** (música propia CC0, sin voz genérica, sin
  narración).
- Español en pantalla, **una cifra por plano**, coma decimal.
- Sin leyenda de crédito al autor original en el vídeo ni en el
  README/texto (la fuente queda solo en docs internos).
- Toda función nueva o tocada lleva comentario/docstring en español.
- Tests en verde (pytest del proyecto).
- Commit en `dev` + push a `origin/dev`. Informe con HEAD, tests,
  md5 del vídeo y números medidos.

## Esqueleto maestro (45 s, guía §2.3)

Capas fijas: logo v2 (gráfico, no solo texto) en cabecera desde el
fotograma 0 junto a `REOX LAB`; pastilla de herramienta bajo la
cabecera (y ≈ 130–200, NUNCA en el pie); simulación a cuadro
completo 9:16, paneles grandes sin aire vacío; música propia CC0;
zonas seguras libres.

1. **0–3 s — Gancho:** la cuña cilíndrica YA girando / la cajita
   con sus arcos en movimiento desde el fotograma 0, con la
   pregunta en grande encima (1 línea): «¿Por qué aparece una r
   extra?». Cero código. Nada de portada estática de título.
2. **3–10 s — Referencia:** dos arcos con la misma abertura
   angular Δθ a radios distintos: el de radio mayor mide más;
   el arco de radio r* mide r*·Δθ. Una cifra por plano.
3. **10–20 s — Cambio:** la cajita de cerca: arco r*·Δθ por
   espesor radial Δr por altura Δz → ΔV ≈ r*·Δr·Δθ·Δz; se
   muestra cómo crece el volumen con el radio.
4. **20–24 s — Núcleo técnico:** sobre la simulación, fragmento
   FIJO de 1–6 líneas clave del código real, letra grande, sin
   recortar. Usar líneas reales del código, p. ej. el cálculo de
   ΔV o de la suma de Riemann. El archivo completo queda en el
   repo y enlazado en la descripción.
5. **24–36 s — Contraste:** los siete refinamientos (n = 3, 4, 6,
   8, 16, 24, 32 por coordenada): la suma de Riemann se acerca
   al exacto al refinar; 27 cajitas → 1,1257 m³ frente a
   32 768 cajitas → 1,1732 m³.
6. **36–42 s — Veredicto:** se responde la pregunta inicial con
   los números medidos: la r extra viene del arco r*·Δθ; el
   volumen exacto es V = 3π/8 m³ ≈ 1,1781 m³ y la suma con
   32 768 cajitas ya da 1,1732 m³. Una cifra principal por plano,
   con su contexto.
7. **42–45 s — Tarjeta final (3 s, diseño único):** fondo vino
   `#80001E` a pantalla completa, «¡Suscríbete!» en dorado, lema
   «Ciencia y tecnología sin humo» en blanco, `@reoxlab` en
   dorado. Solo al final; el veredicto ya terminó. Sin pie de
   crédito, sin mención de audio dentro del vídeo.

## Números (NO cambian; medidos en la corrida, a re-verificar en el repo)

- Arco de radio r*: r*·Δθ.
- Cuña: 1 ≤ r ≤ 2 m, π/6 ≤ θ ≤ 5π/12, 1 ≤ z ≤ 2 m; f = 1.
- Suma de Riemann con 27 cajitas (n = 3): 1,1257 m³.
- Suma de Riemann con 32 768 cajitas (n = 32): 1,1732 m³.
- Volumen exacto: V = 3π/8 m³ ≈ 1,1781 m³.
  (Fórmula general: V = ½(β − α)(b² − a²)(d − c).)
- Siete refinamientos: n = 3, 4, 6, 8, 16, 24, 32 divisiones por
  coordenada.
- Punto muestra: al 30 % de cada intervalo radial y en el punto
  medio de los intervalos angular y vertical.
- Herramienta: PENDIENTE — verificar en el repo
  (probablemente Python/Matplotlib o Manim) y documentarla.

## Qué quitar respecto a v1.0.0

- La portada estática de título 0–3 s (ahora gancho con la cuña
  en movimiento desde t=0 y la pregunta encima).
- La cabecera solo texto sin logo v2 (ahora logo v2 gráfico en
  cabecera desde t=0).
- La duración 46,0 s (ahora 45,0 s exactos).
- El aire negro vacío alrededor de la simulación (ahora paneles
  grandes que llenan el cuadro 9:16).
- La música «Heroic Age» CC BY 3.0 (ahora música propia CC0
  sintetizada; corregir el pie en el cron y en el texto; quitar
  el pie de música de dentro del vídeo).
- «Suscríbete» sin ¡! en la tarjeta final (ahora
  «¡Suscríbete!»).

## Render

Reutilizar el modelo y el render de la v1.0.0 adaptando duraciones
y escenas al esqueleto de arriba (la simulación y los números no
cambian). Música: sustituir «Heroic Age» por música propia CC0
(replicar `soundtrack()` de `pong-ia/render.py`, variante pulso
rítmico, CC0 1.0) y documentarla en el README.
Añadir/actualizar tests: duración 45,0 s; 1080×1920; 30 fps; pista
de audio presente; primer fotograma con simulación en movimiento
(cuña/cajita animándose, no portada estática); tarjeta final solo
en los últimos 3 s; logo v2 presente en cabecera; pastilla de
herramienta bajo la cabecera (no en el pie); **ausencia de leyenda
de crédito en los fotogramas** (sin «Inspirado», sin autor);
verificación numérica de las sumas de Riemann (27 cajitas →
1,1257 m³; 32 768 cajitas → 1,1732 m³) y del exacto 3π/8 m³ ≈
1,1781 m³.

## Verificación antes de entregar

- `ffprobe`: 1080×1920, 30 fps, 45,0 s, pista de audio presente.
- Fotogramas leídos: t≈0 (gancho en movimiento), t≈22 (núcleo
  técnico con fragmento de código), t≈39 (veredicto), t≈43,5
  (tarjeta vino única).
- `md5sum` del vídeo anotado en el informe.
- `git log --oneline -3` y `git status` limpio tras el push;
  HEAD = origin/dev.
- Crons (SOLO tras verificar, los actualiza el coordinador):
  IG/Threads `publish-volumen-cilindricas-ig-threads` (5 feb
  19:00) a v1.1.0. FB/YT (`schedule-volumen-cilindricas-fb-yt-jan8`,
  dispara vie 8 ene 19:00) y X (`schedule-volumen-cilindricas-x-jan8`,
  dispara vie 8 ene 19:00): si el re-render termina antes de que
  disparen, el coordinador los actualiza a v1.1.0; si no,
  programarán la v1.0.0. **Los tres crons llevan DOS guardas:
  (1) el archivo debe existir y medir 46,0 s y 1080×1920, si no
  NO publican/programan nada; (2) la herramienta de animación
  debe estar resuelta en el texto de publicación, si no NO
  publican/programan nada. Al actualizar a v1.1.0 hay que cambiar
  la ruta al nuevo archivo, la duración exigida a 45,0 s y la
  música a CC0 propia, y completar la herramienta en el texto;
  MANTENER ambas guardas (con los valores nuevos).**
