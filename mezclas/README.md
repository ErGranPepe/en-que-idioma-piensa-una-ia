# Seis IA, seis dietas

Tercera parte de [¿En qué idioma piensa una IA?](../README.md) y de [Cuatro IA gemelas](../gemelas/README.md). Se ve y se toca en https://en-que-idioma-piensa.pages.dev/mezclas/

[OpenEuroLLM](https://huggingface.co/openeurollm) entrenó la misma IA seis veces desde cero: 2.150 millones de parámetros, 24 capas, el vocabulario de Gemma 3 y 4 billones de fichas de las mismas fuentes. Solo cambia el reparto entre el inglés (con código y mates) y otras 35 lenguas, así que el inglés va del 90 % al 45 % de lo que leyó y el español, de nada al 7,8 %. Hay además dos de 9.000 millones con las mezclas 80-20 y 60-40, y puntos intermedios del entrenamiento.

Las abro capa a capa mientras resuelven un crucigrama en español (171 palabras) y les borro por dentro la palabra inglesa, hasta el 95 % de las capas. La pregunta: ¿una IA que lee menos inglés desde el principio depende menos del inglés?

## Lo que sale

- **No.** A la que menos inglés leyó le duele más perderlo. En las 51 palabras que aciertan las cinco que leyeron otras lenguas, sus opciones de acertar se dividen entre 11 en la 90-10 y entre 16 en la 50-50. Por cada escalón de la mezcla hacia menos inglés, se dividen entre un 7 % más. En logaritmo, por cada escalón hacia más inglés: −0,069 [−0,131; −0,008].
- **Es seguridad.** Las que leyeron menos inglés parten más seguras (4,8 a 1 la 50-50, 1,1 a 1 la 90-10), y una respuesta segura pierde más. Entre respuestas igual de seguras, la diferencia entre mezclas casi desaparece: −0,036 [−0,101; 0,029] por escalón hacia más inglés.
- **Crecer tampoco la suelta.** Las de 9.000 millones pierden más: sus opciones se dividen entre 21 y 17, frente a 12 y 10 en las pequeñas. A igual seguridad, la diferencia cabe en el azar.
- **La palabra francesa sí sigue la mezcla.** Borrarla duele más cuanto menos inglés (y más francés) leyó: de 3,2 a 7,0, también a igual seguridad (−0,197 [−0,252; −0,142] por escalón hacia más inglés). Que el francés se parezca más a la respuesta española explica poco: con eso en la cuenta queda −0,171 [−0,230; −0,113]. No estaba predicho.
- **ALIA sigue sola.** Con la misma vara del estudio 2, ALIA se queda en 3,1 y Salamandra 2B en 3,3. Las de OpenEuroLLM que saben español, entre 10 y 21.
- **El inglés llega con el español.** En los puntos intermedios de la 50-50, al 1 % del entrenamiento acierta 2 de cada 100. En cuanto acierta, quitarle el inglés ya le duele: al 5 %, sus opciones se dividen entre 20.

## Las ocho

| | 2b-en | 2b-90-10 | 2b-80-20 | 2b-70-30 | 2b-60-40 | 2b-50-50 | 9b-80-20 | 9b-60-40 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Inglés en la mezcla | 90 % | 81 % | 72 % | 63 % | 54 % | 45 % | 72 % | 54 % |
| Español | 0 % | menos del 2 % | 3,1 % | 4,7 % | 6,2 % | 7,8 % | 3,1 % | 6,2 % |
| Aciertos en el crucigrama, de cada 100 | 11 | 44 | 49 | 46 | 50 | 49 | 53 | 54 |
| Palabras que acierta y se pueden medir | 19 | 76 | 84 | 79 | 85 | 84 | 91 | 93 |
| Inglés por dentro, máximo entre capas | 43 % | 55 % | 59 % | 52 % | 46 % | 46 % | 83 % | 73 % |
| Sin la palabra inglesa, se divide entre | 6,1 | 10 | 12 | 12 | 10 | 13 | 21 | 17 |
| Sin la francesa | 1,6 | 3,1 | 3,6 | 5,0 | 5,2 | 5,9 | 3,4 | 4,0 |
| Sin la inglesa de otro concepto (control) | 0,96 | 1,09 | 1,06 | 1,05 | 1,05 | 1,07 | 1,02 | 1,08 |

Cada una en las palabras que acierta. «Se divide entre» es exp(lo que baja de media log(p / (1 − p)) de la primera ficha de la respuesta). La de solo inglés casi no sabe español y queda fuera de las comparaciones.

## Las predicciones

Escribí cinco antes de medir, a la 1:00 del 23 de diciembre: [fijado/PLAN-mezclas.md](fijado/PLAN-mezclas.md), con su huella en `PLAN-mezclas.sha256` (el plan empieza por `89e2b70be07decb5`). Acerté 2:

- M0, acerté: la 50-50 acierta más que la 90-10 (49 frente a 44).
- M1, fallé: por dentro lee algo menos la palabra inglesa (54 % frente a 59 %), pero la diferencia, 5,3 [−2,8; 15,4] puntos, incluye el cero. Traduciendo del francés sí sale: 15,2 [7,9; 24,6].
- M2, la que decidía, fallé: la 90-10 no pierde más que la 50-50, sino menos (−0,36 [−0,63; −0,10], 64 palabras).
- M3, acerté: en la 50-50, borrar la inglesa hace más daño que borrar la francesa (0,89 [0,62; 1,17]).
- M4, fallé: escribí que la de 9.000 millones perdería lo mismo que la pequeña; pierde más (−0,59 [−0,94; −0,25] en la 80-20 y −0,43 [−0,74; −0,12] en la 60-40).

Intervalos del 95 % remuestreando palabras (20.000 veces). Cada comparación usa solo las palabras que aciertan todos los modelos que entran en ella. Las cuentas fijadas están hechas dos veces, con dos programas escritos por separado, y salen iguales.

Un cambio después de fijar el plan, anotado en [fijado/PLAN-mezclas-cambios.md](fijado/PLAN-mezclas-cambios.md): para abrir las de 9.000 millones, `codigo/motor.py` proyecta los pesos en memoria compartida. No toca la medida ni las cuentas.

## Qué hay aquí

- `fijado/`: el plan, el cambio posterior y el código tal como estaban, con sus huellas.
- `../codigo/mezclas.py`: la medida (es `gemelas.py` con la opción de abrir puntos intermedios). `../codigo/motor.py`: la carga de pesos.
- `../analisis/mezclas.py`: las cuentas fijadas. `mezclas_doble.py`: la segunda cuenta. `mezclas_extra.py`: lo que no tenía predicción (a igual seguridad, otras lenguas, puntos intermedios). `mezclas_solape.py` y `mezclas_solape_cuenta.py`: el parecido entre francés y español. `mezclas_exporta.py`: los datos de la página.
- `../datos/mezclas*.json`: los resultados. `../resultados/mez_*.npz` y `punto_*.npz`: las salidas sin procesar.

## Para repetirlo

```
cd codigo
python3 mezclas.py openeurollm/datamix-2b-50-50 ../modelos/mez_5050 ../salida/mez_5050.npz --borrar_pesos
python3 mezclas.py openeurollm/datamix-2b-50-50 ../modelos/pt ../salida/mez/punto_5050_0100000.npz --revision iter_0100000
cd ../analisis && python3 mezclas.py && python3 mezclas_doble.py && python3 mezclas_extra.py
```

Con dos núcleos y 16 GB de memoria, sin tarjeta gráfica: unos cuatro minutos por modelo de 2.150 millones. Hecho con Claude, de Anthropic.

## Los modelos

| Modelo | Versión |
|---|---|
| [openeurollm/datamix-2b-en](https://huggingface.co/openeurollm/datamix-2b-en) | `47007a4556` |
| [openeurollm/datamix-2b-90-10](https://huggingface.co/openeurollm/datamix-2b-90-10) | `fd88d9aaac` |
| [openeurollm/datamix-2b-80-20](https://huggingface.co/openeurollm/datamix-2b-80-20) | `52d302c840` |
| [openeurollm/datamix-2b-70-30](https://huggingface.co/openeurollm/datamix-2b-70-30) | `45336f3410` |
| [openeurollm/datamix-2b-60-40](https://huggingface.co/openeurollm/datamix-2b-60-40) | `93680ce45b` |
| [openeurollm/datamix-2b-50-50](https://huggingface.co/openeurollm/datamix-2b-50-50) | `b2396414ad` |
| [openeurollm/datamix-9b-80-20](https://huggingface.co/openeurollm/datamix-9b-80-20) | `66c3229e70` |
| [openeurollm/datamix-9b-60-40](https://huggingface.co/openeurollm/datamix-9b-60-40) | `4c6c7e3267` |

## In short, in English

OpenEuroLLM trained the same 2.15B model from scratch six times, changing only the share of English (from 90 % to 45 % of the 4T training tokens). I read each layer with the logit lens while the models solve a Spanish crossword, and ablate the English word from the residual stream up to 95 % of the depth. Reading less English from the start does not loosen the dependence on English: the model with the least English loses more, not less (16 vs 11 in odds), because it is more confident; at equal confidence the mixes lose about the same. The 9B models lose more too. Ablating the French word hurts more as the share of French grows, and representational overlap explains little of it. ALIA remains the only clearly loose model. Two of five pre-registered predictions held.
