# Cuatro IA gemelas

Segunda parte de [¿En qué idioma piensa una IA?](../README.md). Se ve y se toca en https://en-que-idioma-piensa.pages.dev/gemelas/

El centro HiTZ (UPV/EHU) publicó [copias de una misma IA](https://arxiv.org/abs/2603.28263) que después leyeron una sola lengua: unos 3.500 millones de fichas en euskera, catalán, gallego o español, y 300 millones en inglés.
Las abro capa a capa mientras escriben 171 palabras en las cuatro lenguas y les borro por dentro la palabra inglesa. La pregunta: ¿leer una lengua suelta a una IA del inglés, o solo la hace ir más segura?

## Lo que sale

- **Casi todo es seguridad.** En la lengua que ha leído, cada copia acierta más, parte con más ventaja y le sobreviven más respuestas sin la palabra inglesa. Pero lo que pierde cada respuesta es casi lo mismo.
- **Si la suelta algo, es poco.** Entre respuestas que parten con la misma ventaja, la copia que ha leído la lengua pierde un 13 % menos en Llama 3.1 8B y un 11 % menos en Qwen3 8B. En Llama 2 7B, nada que se distinga de cero. Esta cuenta no estaba en el plan.
- **Crecer tampoco la suelta. ALIA sí lo está.** En español y sin la palabra inglesa, las opciones de acertar se dividen entre 13 en Llama 8B, entre 14 en Llama 70B y entre 3 en ALIA 40B. Tampoco estaba en el plan.

## Las cuentas

Cada fila es la copia que ha leído la lengua menos la media de las otras tres, en las cuatro lenguas y con las mismas palabras. Intervalos del 95 % remuestreando palabras. Llama 2 7B es la repetición y no cuenta para las predicciones; ahí el euskera sale de la tabla, como fijaba el plan, porque no llega a 15 palabras comunes.

| | Llama 3.1 8B | Qwen3 8B | Llama 2 7B |
|---|---|---|---|
| Respuestas que sobreviven sin la palabra inglesa, de cada 100 | 11,7 [8,0; 15,2] | 21,1 [13,1; 28,5] | 9,3 [3,4; 15,3] |
| Lo mismo, quitando la inglesa de otra palabra | 0,3 [−0,6; 1,1] | 1,1 [0,3; 2,3] | 0,2 [−1,1; 1,4] |
| Ventaja que pierde (logaritmo) | 0,10 [−0,02; 0,23] | −0,18 [−0,39; 0,02] | −0,25 [−0,43; −0,08] |
| Ventaja que pierde, entre respuestas igual de seguras | 0,22 [0,09; 0,35] | 0,25 [0,05; 0,45] | −0,06 [−0,25; 0,13] |
| Ventaja de partida (logaritmo) | 1,09 [0,94; 1,25] | 2,02 [1,84; 2,19] | 1,63 [1,45; 1,81] |
| Aciertos en la lengua leída, antes y después | 79 → 93 | 66 → 89 | 60 → 92 |
| Aciertos en las otras tres, antes y después | 79 → 70 | 66 → 61 | 60 → 54 |

«Ventaja» es log(p / (1 − p)) de la ficha con la que empieza la respuesta. En las filas de lo que pierde, un número positivo quiere decir que la copia que ha leído la lengua pierde menos.

## Qué hay aquí

- `fijado/` el plan, el programa de medida y el de las cuentas tal como se fijaron antes de medir. Se comprueban con `cd fijado && sha256sum -c PLAN-gemelas.sha256`.
- `../codigo/gemelas.py` la medida, con el motor de `../codigo/motor.py`.
- `../analisis/gemelas*.py` las cuentas del plan, las que no estaban en el plan, la segunda cuenta escrita aparte y la exportación a la página.
- `../resultados/gem_*.npz` las mediciones sin procesar. `../datos/gemelas.json`, las cifras de la página.

Para repetir una copia:

```
cd codigo
python3 gemelas.py HiTZ/gl_Llama-3.1-8B ../modelos/gl ../resultados/gem_llama_gl.npz --borrar_pesos
cd ../analisis && python3 gemelas.py llama && python3 gemelas_extra.py llama && python3 gemelas_doble.py llama
```

## Las predicciones

Escribí cinco antes de medir. Acerté dos: que aguantaría más en la lengua leída y que quitar otra palabra inglesa no haría lo mismo. Fallé tres: la que decidía (que perdería menos ventaja), que en cada lengua ganaría siempre la que la ha leído (en español no quedaba sitio para mejorar) y que por dentro quedaría al menos el 80 % del inglés (se cumple en 7 de 8 casos).

No ha pasado revisión por pares. Hecho con Claude, de Anthropic.

## In short, in English

HiTZ released copies of the same base model that were further trained on a single language (Basque, Catalan, Galician or Spanish). Each copy gets better and more confident in the language it read, and worse in the others. When the English word is projected out of the residual stream, its answers lose almost the same log-odds as those of its siblings: at equal confidence, about a tenth less in two families and no less in the third. Most of the extra robustness is confidence, not independence from English. ALIA 40B, Spain’s public model, is different: it loses less than half of what Llama 70B loses.
