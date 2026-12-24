# ¿En qué idioma piensa una IA?

[In short, in English](#in-short-in-english)

Siete modelos de lenguaje abiertos, examinados capa a capa mientras resuelven un crucigrama en español. Tres pruebas: **leer** qué palabra
hay en cada capa, **borrar** la palabra en un idioma y ver si el modelo sigue acertando, y **trasplantar** un concepto de un texto en otra lengua.

El estudio completo, con las siete IA en 3D: **https://en-que-idioma-piensa.pages.dev**

Mario Díaz Gómez, diciembre de 2026. Código, mediciones y comprobaciones hechos con Claude (Anthropic).

## Lo principal

- En todos se lee antes la palabra inglesa que la española, aunque en la pregunta no hay nada en inglés.
- Leer no es usar. Sin la palabra inglesa, Llama 3.1 8B conserva 60 de cada 100 respuestas, Salamandra 7B 62, Llama 3.1 70B 76 y ALIA 40B 93.
  Sin la francesa conservan 97, 80, 95 y 98.
- Cuentan el tamaño y la familia, y ninguno basta solo. Con las mismas 127 palabras, sin la inglesa se pierden de más, por cada 100: Llama 8B 38 [30; 47],
  Llama 70B 19 [13; 27], Salamandra 7B 20 [14; 27] y ALIA 40B 5 [1; 9]. Salamandra 2B, la más pequeña, pierde 2, pero apenas pasa por el inglés.
- Un concepto sacado de un texto en euskera, catalán o gallego funciona trasplantado al crucigrama en español.
- Latxa 8B es Llama 8B después de leer euskera (la Latxa más nueva ya está hecha sobre Qwen 3.5 y no entra aquí). Al escribir en euskera sin la palabra inglesa, Llama conserva 69 de cada 100 y Latxa 91. Casi todo es que va más segura:
  el inglés le hace casi la misma falta. Se separa en el segundo estudio, `gemelas/`, con copias que solo se diferencian en la lengua que han leído.
- Leer menos inglés desde el principio tampoco suelta: lo mide el tercer estudio, `mezclas/`, con la misma IA de OpenEuroLLM entrenada seis veces con más o menos inglés.

## Resultados

171 conceptos. Lo que conserva: de cada 100 conceptos que el modelo escribe bien, en cuántos empieza igual (misma primera ficha) la respuesta después de borrar
la palabra en ese idioma desde la entrada hasta el 95 % de las capas. Entre corchetes, intervalo del 95 % por remuestreo de conceptos.

| Modelo | Inglés por dentro (máx.) | Español en esa capa | Conserva sin la francesa | sin la inglesa | sin la española | Trasplante desde el euskera |
| --- | --- | --- | --- | --- | --- | --- |
| Llama 3.1 8B (Meta) | 76 % (capa 24 de 32) | 0,6 % | 97 [92; 100] | 60 [53; 68] | 25 [18; 34] | 91 [84; 96] |
| Qwen3 8B (Alibaba) | 40 % (capa 30 de 36) | 1,1 % | 91 [84; 97] | 32 [25; 39] | 16 [9; 23] | 100 [100; 100] |
| Ministral 3 8B (Mistral) | 76 % (capa 28 de 34) | 0,8 % | 84 [78; 90] | 60 [52; 67] | 29 [22; 36] | 99 [97; 100] |
| Latxa 8B (HiTZ) | 75 % (capa 24 de 32) | 0,6 % | 97 [92; 100] | 69 [61; 76] | 25 [17; 34] | 75 [68; 83] |
| Salamandra 2B (BSC) | 15 % (capa 21 de 24) | 4,0 % | 79 [71; 87] | 80 [72; 87] | 17 [11; 24] | 80 [64; 96] |
| Salamandra 7B (BSC) | 66 % (capa 26 de 32) | 3,9 % | 80 [73; 87] | 62 [54; 69] | 12 [7; 17] | 97 [94; 100] |
| ALIA 40B (BSC) | 61 % (capa 43 de 48) | 11,7 % | 98 [95; 100] | 93 [88; 96] | 47 [39; 54] | 95 [91; 98] |
| Llama 3.1 70B (Meta), solo borrado | 83 % (capa 55 de 80) | 0,7 % | 95 [91; 99] | 76 [69; 82] | 37 [28; 45] | – |

### La misma cuenta, medida de otras maneras

Respuestas que se pierden de más sin la palabra inglesa que sin la francesa, la alemana, la portuguesa o la italiana, por cada 100.

| Modelo | Medida principal | Solo palabras en las que otro idioma ocupa tantas direcciones como el inglés, o más | Solo respuestas que empiezan por tres letras o más | Las 171 palabras a la vez, frente a francés y alemán |
| --- | --- | --- | --- | --- |
| Llama 3.1 8B | 38 [31; 46] | 40 [22; 57] | 36 [25; 47] | 18 [12; 24] |
| Qwen3 8B | 62 [54; 69] | 48 [31; 66] | 62 [51; 73] | 40 [33; 48] |
| Ministral 3 8B | 31 [25; 38] | 31 [18; 43] | 28 [19; 37] | 19 [13; 25] |
| Latxa 8B | 29 [22; 37] | 34 [17; 52] | 33 [23; 44] | 17 [10; 24] |
| Salamandra 2B | 2 [−3; 7] | 6 [−2; 15] | 2 [−5; 8] | 13 [6; 21] |
| Salamandra 7B | 21 [14; 27] | 13 [3; 22] | 19 [12; 27] | 12 [6; 19] |
| ALIA 40B | 6 [3; 10] | 1 [−3; 6] | 4 [1; 7] | 0 [−3; 3] |
| Llama 3.1 70B | 21 [15; 28] | 11 [0; 25] | – | – |

De la palabra inglesa se quitan de media entre 3,7 y 4,4 direcciones; de las otras, entre 1,6 y 2,8. A lo bruto, Salamandra 2B también depende del inglés. Todo esto se repite con `analisis/controles.py`.

### Añadido después de ver los primeros resultados

No estaba en el plan, salvo Latxa, que tiene el suyo (`PLAN-latxa.md`), escrito antes de medirla.

- **Qwen3 8B y el chino.** Con las 82 palabras en las que se puede comparar todo, sin la china conserva 43 de cada 100; sin la inglesa, 39; sin las dos, 29; sin la china y la francesa, 33, que no se distingue de lo anterior. La china y la inglesa van pegadas: borrar la inglesa se lleva un 35 % de la dirección de la china, así que no se puede decir cuál le hace más falta.
- **Ministral 3 8B y el francés.** Borrar la palabra francesa tumba 10 respuestas más por cada 100 que borrar la alemana, la portuguesa o la italiana [4; 16].
- **Vocabulario.** ALIA escribe 38 de sus 169 respuestas con una sola ficha y Llama 70B, 17 de 169. Pero Salamandra 7B usa el mismo vocabulario que ALIA y pierde 20.
- **Borrar la española y además otra.** Hasta el 85 % de las capas, quitar además la inglesa tumba más respuestas que quitar además la francesa: 34 en Llama 3.1 8B, 41 en Qwen3 8B, 24 en Ministral 3 8B, 34 en Latxa 8B. En Salamandra 7B, 4 [−1; 10]. En ALIA y en Salamandra 2B el máximo de inglés viene después; hasta el 95 %, 5 [2; 9] y 1 [−3; 5].
- **Latxa frente a Llama 8B.** Es el mismo modelo antes y después de leer 4,3 millones de documentos en euskera. Sin la palabra inglesa, en euskera Llama conserva 69 de cada 100 y Latxa 91: 22 más [12; 33], 86 conceptos. En español pasa de 64 a 68; en catalán, de 94 a 86; en gallego, de 80 a 72. Casi todo es que va más segura (ver `gemelas/`): con los 45 conceptos que los dos contestan con más del 50 % de seguridad, la diferencia es de 7, con un intervalo de −4 a 18. Se repite con `analisis/latxa.py`.

El plan fijaba el borrado hasta el 85 % de las capas. En ALIA y en Salamandra 2B el inglés tiene su máximo después de ese punto, así que la tabla usa el 95 %;
las predicciones se juzgan con la medida del plan (`python3 resumen.py modelo`). Llama 70B y el borrado doble se añadieron después de ver los primeros resultados.

El plan con las predicciones se escribió antes de medir los modelos grandes (`PLAN.md`, huella SHA-256 en `PLAN.sha256`). La segunda predicción,
que borrar el inglés no tendría nada de especial, **falló**: solo Salamandra 2B cumple sus dos condiciones. Los pilotos fueron con Salamandra 2B y con Qwen3 1.7B.

## Cómo repetirlo

Sin tarjeta gráfica: dos núcleos, 16 GB de memoria y sitio en disco para dos o tres ficheros de pesos. El motor (`codigo/motor.py`) trae cada fichero de Hugging Face,
comprueba su huella, pasa por esa capa todos los textos y lo borra. Así, Llama 70B (141 GB) pasa por un ordenador con 16 GB de memoria.

```bash
pip install -r requirements.txt
mkdir -p nuevos && cd codigo                                             # lo nuevo se guarda aparte, para no pisar resultados/
python3 prueba_motor.py BSC-LT/salamandra-2b ../modelos/s2              # compara el motor, capa a capa, con transformers
python3 experimento.py BSC-LT/salamandra-2b ../modelos/s2 ../nuevos/s2.npz --completo
python3 doble.py BSC-LT/salamandra-2b ../modelos/s2 ../nuevos/doble_s2.npz

# las cifras, a partir de lo que ya está en resultados/
cd ../analisis
python3 resumen.py s2
python3 controles.py && python3 latxa.py && python3 chino.py
python3 tokenizadores.py && python3 fichas_control.py && python3 solape.py s2 ../tokenizadores/salamandra
python3 exporta.py                                                       # rehace resultados/cifras.json, que es lo que enseña la página

# control de tamaño: solo el borrado, con menos casos
cd ../codigo
python3 doble.py unsloth/Meta-Llama-3.1-70B ../modelos/llama70 ../nuevos/doble_llama70.npz --borrar_pesos --casos es,en,fr,de,pt --puntos .75,.85,.95 --sin_calcos --entera ''
```

Salamandra 2B y 7B se midieron con `--completo`, que suelta el borrado a más profundidades; los demás, sin esa opción y con `--borrar_pesos`.
`resultados/s2.npz` lleva además una lectura de frases corrientes que no entra en el estudio.

## Qué hay

- `PLAN.md` y `PLAN-latxa.md` lo que iba a medir y lo que esperaba, fijado antes. Se comprueban con `sha256sum -c PLAN.sha256`.
- `datos/conceptos.tsv` 171 conceptos en nueve lenguas, con sus pistas en español y en inglés.
- `datos/chino.tsv` los mismos conceptos en chino.
- `datos/calcos.tsv` 115 frases en dos versiones: la española y el calco del inglés. Prueba suelta, solo con Llama 8B: quitarle las palabras inglesas no cambió cuál prefiere. No entra en el estudio.
- `codigo/` el motor y los experimentos.
- `analisis/` cifras, intervalos y controles.
- `resultados/` lo que salió de cada modelo, sin procesar; `cifras.json`, todo lo que enseña la página; y `motor_frente_a_transformers.txt`, la comparación del motor.
- `navegador/` el motor en WebGPU para ejecutar Salamandra 2B en una pestaña, leer sus capas y borrarle palabras en vivo.
- La página entera está en la rama [`web`](../../tree/web).

## Límites

Sin revisión por pares. Palabras sueltas y corrientes; modelos base; se interviene solo en el punto donde se contesta; la dirección de la palabra inglesa puede llevar parte del concepto;
las palabras en gallego y euskera están contrastadas con diccionarios, no revisadas por hablantes.

## In short, in English

Seven open language models solve a crossword in Spanish while every layer is read with the logit lens. In all of them the English word shows up
before the Spanish one. Then the English word is projected out of the residual stream, from the input to 95 % of the layers. Of every 100 answers they
had right, Qwen3 8B keeps 32, Llama 3.1 8B 60, Salamandra 7B 62, Llama 3.1 70B 76 and ALIA 40B, Spain's public model, 93. Projecting out the French,
German, Portuguese or Italian word costs less in all five. Size and model family both matter, about equally, and neither is enough on its own.

Latxa 8B is Llama 3.1 8B after continued pretraining on 4.3 million Basque documents (the newest Latxa is built on Qwen 3.5 and is not covered). Writing in Basque without the English word, Llama keeps 69
of every 100 answers and Latxa 91. Most of the gap is confidence, not independence from English: see `gemelas/`, the second study, with twin models that differ only in the language they read next.

The predictions were written down before measuring (`PLAN.md`, `PLAN-latxa.md`). The main one, that English would not matter, failed. Not peer reviewed.

## Licencia

Código: MIT. Datos y textos: CC BY 4.0. Los modelos tienen la suya: Salamandra y ALIA, Apache 2.0.
