# ¿Por qué aparece una r extra?

En coordenadas cilíndricas, dos arcos con la misma abertura angular
tienen longitudes distintas si cambia el radio. En una cajita de la
partición, el arco de radio $r^*$ mide $r^*\Delta\theta$. Al multiplicar
esa longitud por el espesor radial $\Delta r$ y la altura $\Delta z$,
se obtiene la aproximación local del volumen $\Delta V \approx r^*\Delta r\,\Delta\theta\,\Delta z$.

En el vídeo se integra $f=1$ sobre una cuña con radios y alturas entre
1 y 2 m, y con ángulos entre $\pi/6$ y $5\pi/12$. Con 27 cajitas, la
suma de Riemann da $1{,}1257\,\mathrm{m}^3$. Con 32 768 cajitas se
obtiene $1{,}1732\,\mathrm{m}^3$. El volumen exacto es
$3\pi/8\,\mathrm{m}^3$, aproximadamente $1{,}1781\,\mathrm{m}^3$.

Se muestran siete refinamientos, con $n=3,4,6,8,16,24,32$ divisiones
por coordenada. El punto muestra se coloca al 30 % de cada intervalo
radial y en el punto medio de los intervalos angular y vertical.

Simulado y animado en Python (paneles 3D con Matplotlib, composición con
pygame y codificación con FFmpeg). Código completo en el repositorio de
Reox Lab (`volumen-cilindricas`).

Música propia sintetizada en Python (pulso rítmico, CC0 1.0).
