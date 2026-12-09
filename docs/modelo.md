# El elemento de volumen en coordenadas cilíndricas

El radio fija la longitud de un arco para un ángulo dado. En una celda
de la partición se toma el arco de radio $r^*$, cuya longitud es
$r^*\Delta\theta$. Se mide $r^*$ en metros y la abertura
$\Delta\theta$ en radianes. Las otras dos longitudes son el espesor
radial $\Delta r$ y la altura $\Delta z$, ambos en metros.

$$
\Delta V \approx r^*\Delta r\Delta\theta\Delta z.
$$

Aquí $\Delta V$ es el volumen de la celda. La misma idea da
$dV=r\,dr\,d\theta\,dz$ en el límite, donde $r$ es el radio de cada
punto y $dr$, $d\theta$ y $dz$ son los diferenciales de las tres
coordenadas. Para una celda finita, su volumen exacto se obtiene al
usar el punto medio radial en el producto. Se elige otro punto en el
vídeo para mostrar cómo converge la suma.

## Partición y muestreo

Se dividen los intervalos $[a,b]$, $[\alpha,\beta]$ y $[c,d]$ en $n$
partes iguales, donde $a,b$ son los radios interior y exterior,
$\alpha,\beta$ son los límites angulares y $c,d$ son las alturas
inferior y superior. Cada producto de tres subintervalos define una
celda en el espacio de parámetros. Su imagen en el espacio cartesiano
tiene aristas curvas.

$$
r_i^*=r_{i-1}+0{,}3\,\Delta r,\qquad
\theta_j^*=\theta_{j-1}+\tfrac12\Delta\theta,\qquad
z_k^*=z_{k-1}+\tfrac12\Delta z.
$$

Aquí $r_{i-1}$, $\theta_{j-1}$ y $z_{k-1}$ son los bordes inferiores
de la celda $(i,j,k)$. Se usa el 30 % del ancho radial porque reproduce
las dos sumas legibles en la referencia a cuatro decimales. En las
otras dos coordenadas se usan los puntos medios. Para $f=1$, la suma
depende del punto radial y es independiente de los otros dos puntos
muestra.

En el ejemplo, la media de los radios muestra es $1{,}5-0{,}2/n$.
Al multiplicarla por el ancho radial, la abertura angular y la altura
de la cuña, se obtiene

$$
S_n=\left(1{,}5-\frac{0{,}2}{n}\right)\frac{\pi}{4}\,\mathrm{m}^3.
$$

Aquí $S_n$ es la suma con $n^3$ celdas. En la tabla 1 se comparan
los siete refinamientos calculados en Python mediante la suma de
los términos individuales. Los valores se acercan al volumen exacto
desde abajo y el error decrece como $1/n$.

**Tabla 1.** Refinamientos de la partición para $f=1$.

| $n$ | Celdas | $S_n$ (m³) |
|---:|---:|---:|
| 3 | 27 | 1,1257 |
| 4 | 64 | 1,1388 |
| 6 | 216 | 1,1519 |
| 8 | 512 | 1,1585 |
| 16 | 4 096 | 1,1683 |
| 24 | 13 824 | 1,1716 |
| 32 | 32 768 | 1,1732 |

## Volumen exacto

Para $f=1$ se integra $r$ sobre $1\leq r\leq2$,
$\pi/6\leq\theta\leq5\pi/12$ y $1\leq z\leq2$. Los radios y las
alturas se expresan en metros. Se obtiene

$$
V=\tfrac12(\beta-\alpha)(b^2-a^2)(d-c)
 =\tfrac{3\pi}{8}\,\mathrm{m}^3
 \approx 1{,}1781\,\mathrm{m}^3,
$$

donde $V$ es el volumen de la cuña. La abertura es $\pi/4$ radianes,
la diferencia de cuadrados de los radios es $3\,\mathrm{m}^2$ y la
altura es $1\,\mathrm{m}$. Al evaluar la expresión exacta `3*pi/8` en Python se obtiene
$1{,}1780972450961724\,\mathrm{m}^3$.

## Adaptación de Reox Lab

Se conserva la pregunta geométrica del reel de referencia de @matheorems
(mencionado únicamente en documentación interna). La versión v1.1.0 de
Reox Lab usa rótulos en español, tipografía Montserrat, fondo carbón,
acentos vino y dorado, logotipo circuito dorado v2, esqueleto maestro
de 45,0 s exactos y música propia sintetizada bajo licencia CC0 1.0.
Los paneles 3D se generan con Matplotlib y la composición 9:16 con
pygame, Pillow, Pygments y FFmpeg.
