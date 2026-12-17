# Taller L · Microeconomía II (semanas 13 a 15)

## Parte A · Punto 6: modelo de equilibrio general computable

Modelo: `semana13_egc/02_modelo_egc.py`, calibrado con la MCS de 2015. Cifras en miles de millones de pesos de 2015.

### A0

- **Sectores:** AGRO, MIN e IND son transables (precio interno `e · pw`, con `pw` el precio mundial). SERV es no transable: su precio `P_SERV` lo fijan la oferta y la demanda internas.
- **Numerario:** el IPC, un índice Cobb-Douglas de los precios al consumidor, vale 1.
- **Cierre macro:** el ahorro externo `F` está fijo en dólares, hay pleno empleo con salario flexible y el capital está fijo en cada sector. Las incógnitas son `e`, `w` y `P_SERV`; el mercado de divisas se cumple por la ley de Walras.
- **Parámetros:** (a) precio mundial del agro, `pw["AGRO"]`; (b) productividad del agro, `A["AGRO"]`; (c) ahorro externo, `F`.
- **Tasa de cambio real:** el código usa `e` directamente. Con el IPC como numerario y los precios externos normalizados (P\* = 1), TCR = e · P\* / IPC = e. Si sube, hay depreciación real; si baja, apreciación.

### A1

El modelo base converge: el residuo máximo de las ecuaciones de equilibrio es 1,7·10⁻¹⁶ y todos los precios valen 1. Reproduce exactamente la MCS: producción, salarios, rentas del capital y consumo de cada sector. El mercado de divisas cierra con un residuo de 2·10⁻¹⁰, así que se cumple la ley de Walras. El resultado base está en `parteA_egc/A1_resultado_base.csv`.

### A2–A3

El salario real es `w / IPC`, deflactado con el IPC del modelo. El bienestar es el gasto interno real `Y / IPC`, la medida que usa el modelo. La producción es el valor agregado real.

**(i) Precio mundial del agro × 1,20**

| Variable | Base | Nuevo | Cambio % |
|---|---:|---:|---:|
| Tasa de cambio real | 1,0000 | 0,9619 | −3,81 |
| Salario real | 1,0000 | 1,0241 | +2,41 |
| Bienestar | 861.507 | 865.192 | +0,43 |
| Producción AGRO | 48.584 | 60.942 | +25,44 |
| Producción MIN | 46.891 | 45.896 | −2,12 |
| Producción IND | 96.582 | 87.167 | −9,75 |
| Producción SERV | 517.002 | 512.999 | −0,77 |

| Sector | Empleo base | Empleo nuevo | Cambio % | Capital base | Capital nuevo | Cambio % |
|---|---:|---:|---:|---:|---:|---:|
| AGRO | 26.531 | 40.179 | +51,44 | 22.053 | 22.053 | 0,00 |
| MIN | 9.752 | 8.796 | −9,80 | 37.139 | 37.139 | 0,00 |
| IND | 37.402 | 28.699 | −23,27 | 59.180 | 59.180 | 0,00 |
| SERV | 276.168 | 272.179 | −1,44 | 240.834 | 240.834 | 0,00 |

**(ii) Productividad del agro × 0,95**

| Variable | Base | Nuevo | Cambio % |
|---|---:|---:|---:|
| Tasa de cambio real | 1,0000 | 1,0087 | +0,87 |
| Salario real | 1,0000 | 0,9930 | −0,70 |
| Bienestar | 861.507 | 858.886 | −0,30 |
| Producción AGRO | 48.584 | 44.308 | −8,80 |
| Producción MIN | 46.891 | 47.143 | +0,54 |
| Producción IND | 96.582 | 97.918 | +1,38 |
| Producción SERV | 517.002 | 517.308 | +0,06 |

**(iii) Ahorro externo × 0,5**

| Variable | Base | Nuevo | Cambio % |
|---|---:|---:|---:|
| Tasa de cambio real | 1,0000 | 1,0342 | +3,42 |
| Salario real | 1,0000 | 0,9890 | −1,10 |
| Bienestar | 861.507 | 829.944 | −3,66 |
| Producción AGRO | 48.584 | 51.660 | +6,33 |
| Producción MIN | 46.891 | 47.669 | +1,66 |
| Producción IND | 96.582 | 100.793 | +4,36 |
| Producción SERV | 517.002 | 508.625 | −1,62 |

### A4

Los tres choques convergen (residuo máximo de 5·10⁻¹⁶) y en todos el mercado de divisas cierra con un residuo menor que 3·10⁻¹⁰, así que se cumple Walras. Los signos tienen sentido:

- En (i), la bonanza aprecia la moneda y saca recursos de los demás transables.
- En (ii), la caída de productividad deprecia levemente la moneda, reduce el bienestar y favorece un poco a los otros transables. AGRO cae más que 5 % porque además pierde trabajadores.
- En (iii), con menos ahorro externo la moneda se deprecia, se expanden los transables, se contrae SERV y cae el bienestar.

Dos resultados del choque (i) conviene tenerlos presentes. La producción de SERV cae (−0,77 %) aunque su precio relativo sube. Y el capital no cambia en ningún sector, porque el modelo lo fija.

### A5

1. **Efecto gasto.** La bonanza sube el ingreso real (bienestar +0,43 %), entran más divisas y el tipo de cambio real se aprecia 3,81 %. Los no transables se encarecen frente a los transables: el precio relativo P_SERV/e sube 4,74 %. Sin embargo, en este modelo la cantidad de SERV no sube (su producción cae 0,77 %). Con demanda Cobb-Douglas, el gasto en SERV es una fracción fija del ingreso, y su precio sube más que el ingreso real.
2. **Efecto movimiento de recursos.** El precio interno del agro sube 15,4 % (el 20 % en dólares menos la apreciación) y el agro contrata 51,4 % más trabajadores (de 26.531 a 40.179). De los 13.648 trabajadores que gana, 8.703 (el 64 %) salen de la industria, cuyo empleo cae 23,3 %. El capital está fijo por sector, así que no se traslada. Lo que cambia es su rentabilidad: sube 55 % en el agro y cae 21 % en la industria, que es la señal que lo movería en el largo plazo.
3. **Resultado.** La industria pierde por los dos lados: su precio en pesos cae 3,8 % por la apreciación y su costo laboral sube (salario real +2,41 %). Su producción cae 9,75 %, de 96.582 a 87.167.

---

## Parte B · Punto 10(c): subasta con precio de reserva

### B0

- **Valores:** `rng.uniform(0, 100, size=(simulaciones, n))`. Cada fila es una subasta y cada columna un postor, con valores independientes y uniformes en [0, 100].
- **Recaudo:** el objeto se vende si el valor más alto alcanza la reserva. En segundo precio, el ganador paga el máximo entre la segunda puja y la reserva. Si nadie alcanza la reserva, el recaudo es 0.
- **Parámetros:** número de postores (columnas de la matriz), reserva, número de simulaciones (100.000 en el original; aquí 200.000) y semilla (20261210).

### B1–B2

Dos postores, 200.000 simulaciones, semilla 20261210.

| Reserva | Recaudo promedio | Error estándar | Teoría | Diferencia en EE |
|---:|---:|---:|---:|---:|
| 0 | 33,31 | 0,053 | 100/3 = 33,33 | −0,51 |
| 50 | 41,71 | 0,057 | 125/3 = 41,67 | +0,69 |

Los dos resultados quedan a menos de un error estándar de la teoría, es decir, dentro de la banda de 2–3 errores estándar. Con reserva 50 se recauda más que sin reserva.

### B3

![Recaudo vs. reserva](parteB_subastas/B3_recaudo_vs_reserva.png)

El máximo simulado está en r = 50 (recaudo de 41,71), justo en el óptimo teórico para un comprador uniforme en [0, 100].

### B4

Con dos postores la competencia es débil, y sin reserva el ganador paga el valor del segundo, que en promedio es solo 33,3. La reserva de 50 actúa como un postor adicional. Cuando solo uno de los dos valora el objeto en más de 50 (probabilidad 1/2), lo obliga a pagar 50 en vez del segundo valor, que en ese caso promedia 25: eso suma 1/2 · 25 = 12,5. El costo es que, cuando ambos valores están por debajo de 50 (probabilidad 1/4), el objeto no se vende y se pierde un recaudo que habría promediado 50/3 ≈ 16,7: eso resta 1/4 · 16,7 ≈ 4,2. La ganancia neta es 8,3, igual a la diferencia simulada (41,71 − 33,31 = 8,40). Por eso conviene arriesgarse a no vender.

---

## Parte C · Punto 17: elección de colegios con el mecanismo de Boston

### C0

- **`PARTE_SOFISTICADA`:** fracción de familias sofisticadas. Cada familia es sofisticada con esa probabilidad.
- **`LARGO`:** número de colegios en la lista de cada familia (sus `LARGO` preferidos). Quien no queda en ninguno queda sin asignar.
- **Familias ingenuas:** reportan su lista verdadera.
- **Familias sofisticadas:** si su primera opción está sobredemandada (más primeras opciones que cupos) y no tienen prioridad en ella (ni hermano ni cercanía), la pasan al final de la lista, de modo que su segunda opción, la "segura", queda de primera. Si no, reportan la verdad. En promedio, esto cambia la lista del 35,5 % de las sofisticadas.
- **(a) Envidias justificadas:** pares (familia, colegio) en los que la familia prefiere ese colegio a su asignación y el colegio tiene un cupo libre o admitió a alguien con menos prioridad. Se evalúan con las preferencias verdaderas.
- **(b) Puesto promedio:** posición del colegio asignado en la lista verdadera (1 = primera opción; sin asignar = LARGO + 1), promediada por tipo de familia.
- **Aleatoriedad:** sí. Un generador con semilla fija (15) sortea los cupos, las ubicaciones, las preferencias, las prioridades y quién es sofisticada. Aquí cada repetición *k* usa la semilla 15 + *k*, con *k* = 0, …, 199.

### C1–C3

Mecanismo de Boston: media (desviación estándar) en 200 repeticiones. Las filas con PARTE = 0,95 y 1,0 son el extra de C3.

| LARGO | PARTE | Envidias justificadas | Puesto ingenuas | Puesto sofisticadas | Ventaja (ingenuas − sofisticadas) |
|---:|---:|---:|---:|---:|---:|
| 3 | 0 | 143,0 (31,8) | 1,806 (0,117) | no aplica | no aplica |
| 3 | 0,4 | 127,7 (31,2) | 1,891 (0,137) | 1,760 (0,121) | 0,132 (0,117) |
| 3 | 0,8 | 110,9 (42,0) | 1,960 (0,191) | 1,851 (0,119) | 0,109 (0,170) |
| 3 | 0,95 | 109,0 (53,0) | 1,971 (0,295) | 1,882 (0,118) | 0,088 (0,275) |
| 3 | 1,0 | 107,7 (56,6) | no aplica | 1,892 (0,117) | no aplica |
| 5 | 0 | 227,4 (52,3) | 1,992 (0,154) | no aplica | no aplica |
| 5 | 0,4 | 206,4 (47,4) | 2,126 (0,188) | 1,873 (0,156) | 0,253 (0,161) |
| 5 | 0,8 | 183,4 (53,5) | 2,251 (0,277) | 2,013 (0,156) | 0,237 (0,241) |
| 5 | 0,95 | 179,5 (62,3) | 2,275 (0,432) | 2,063 (0,158) | 0,212 (0,393) |
| 5 | 1,0 | 177,2 (65,3) | no aplica | 2,079 (0,160) | no aplica |

![Ventaja de las sofisticadas](parteC_escuelas/C4_ventaja_vs_parte.png)

### C4

**a) Envidias justificadas.** Aumentan con LARGO: con listas de 5 colegios siempre hay más envidias que con 3 (227 frente a 143 cuando nadie juega), porque cada familia tiene más colegios por encima de su asignación. En cambio, disminuyen al subir PARTE_SOFISTICADA: entre 0 y 1 pasan de 143 a 108 (LARGO 3) y de 227 a 177 (LARGO 5). Esto ocurre porque cada sofisticada tiene menos envidias justificadas que cada ingenua (con LARGO 5, entre 0,22 y 0,30 por familia frente a entre 0,38 y 0,48), así que el total baja a medida que aumentan las sofisticadas. En la ciudad única del script original (semilla 15) las envidias suben (de 235 a 253), pero ese no es el caso típico.

**b) Puesto promedio.** Los dos tipos empeoran a medida que más familias juegan:

- Ingenuas: de 1,81 a 1,97 (LARGO 3) y de 1,99 a 2,28 (LARGO 5).
- Sofisticadas: de 1,76 a 1,89 (LARGO 3) y de 1,87 a 2,08 (LARGO 5).

En promedio, las sofisticadas siempre quedan mejor que las ingenuas. El puesto promedio de todas las familias también empeora: de 1,81 a 1,89 (LARGO 3) y de 1,99 a 2,08 (LARGO 5).

**c) Ventaja cuando casi todas juegan.** La ventaja se reduce entre 40 % y 95 % de sofisticadas: de 0,13 a 0,09 con LARGO 3 y de 0,25 a 0,21 con LARGO 5. La lógica de Boston explica el patrón:

- Quien pone una escuela segura de primera la obtiene en la ronda 1. Con PARTE = 0,4, eso les pasa al 69 % de las sofisticadas que cambian su lista.
- La ingenua que arriesga con una escuela sobredemandada solo entra el 14 % de las veces. Si la rechazan, compite en la ronda 2 por cupos que ya se llenaron en la ronda 1.
- Cuando casi todas juegan, las escuelas seguras se llenan: la admisión baja a 65 % con PARTE = 1. A la vez, la escuela popular se descongestiona: las ingenuas que arriesgan entran el 17 % de las veces con PARTE = 0,95. Por eso la ventaja se diluye.
- Desde 80 % de sofisticadas, jugar deja a las sofisticadas peor que si todas dijeran la verdad. Con PARTE = 1, pierden 0,09 puestos frente al mundo sincero.

**d) Contraste con Gale-Shapley.** Con estudiantes que proponen, decir la verdad es una estrategia dominante: ninguna familia mejora su asignación mintiendo, haga lo que haga el resto. Por eso no hay carrera estratégica ni ventaja por ser sofisticada. Con reportes sinceros, Gale-Shapley no tuvo ninguna envidia justificada en las 200 ciudades, porque su asignación es estable; Boston tuvo en promedio 143 y 227. Y si las sofisticadas aplican la misma regla en Gale-Shapley, en promedio quedan peor (pierden 0,01 puestos), así que no tiene sentido jugar.

---

## Cómo reproducir

Se necesita Python 3 con numpy, scipy, pandas y matplotlib (se usó Python 3.14.6). Esta carpeta debe estar en la raíz del repositorio del curso (`Microeconomia_II-main/`), porque los scripts usan sus datos y su código. Desde ella:

```bash
(cd parteA_egc && python parteA_egc.py)              # ~5 s
(cd parteB_subastas && python parteB_subastas.py)    # ~5 s
(cd parteC_escuelas && python parteC_escuelas.py)    # ~3,5 min
```

Las semillas son fijas, así que los resultados se repiten exactamente.
