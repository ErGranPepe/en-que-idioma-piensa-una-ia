# Plan del estudio 2: gemelas

Escrito el 22 de diciembre de 2026 a las 21:20, antes de medir ninguna de las siete copias nuevas.
Lo que ya sé: los resultados del estudio 1, que incluyen Llama 3.1 8B, Latxa 8B y Qwen3 8B. De las demás solo he leído la ficha.

## La pregunta

En el estudio 1, Latxa (Llama después de leer euskera) aguantaba más que Llama sin la palabra inglesa cuando escribía en euskera: 91 frente a 69.
Dejó dos dudas: era un solo caso, y buena parte podía ser que Latxa va más segura.

¿Leer una lengua suelta a una IA del inglés en esa lengua, o solo la hace ir más segura?

## Las gemelas

El centro HiTZ (UPV/EHU) tiene publicadas copias de la misma IA de partida que después han leído una sola lengua: unos 3.500 millones de fichas en euskera,
catalán, gallego o español, y 300 millones en inglés para que no lo olviden. La misma cantidad y el mismo método (arXiv 2603.28263).

- Familia Llama 3.1 8B: la original, `cat_Llama-3.1-8B`, `gl_Llama-3.1-8B`, `es_Llama-3.1-8B` y, para el euskera, `Latxa-Llama-3.1-8B`, que es algo anterior.
- Familia Qwen3 8B: la original, `eu_Qwen3-8B-Base`, `cat_Qwen3-8B-Base`, `gl_Qwen3-8B-Base` y `es_Qwen3-8B-Base`.

## Qué hago

Cada una escribe en las cuatro lenguas las 171 palabras del estudio 1. Traduce del francés, para que en el ejercicio no haya ni español ni inglés.
Le borro por dentro la palabra inglesa, desde la entrada hasta el 85 % de las capas (27 de 32 en Llama, 31 de 36 en Qwen), como en los planes anteriores.

Dos medidas, sobre las respuestas que empiezan bien:

- AGUANTE. La respuesta sigue empezando por la misma ficha.
- VENTAJA. Cuánto baja el logit de esa ficha, log(p / (1 − p)), al quitar la palabra. Una IA más segura parte de más arriba, pero eso no hace que baje menos.

## La cuenta

Sale una tabla de 4 × 4: qué ha leído cada gemela y en qué lengua escribe. La diagonal es cada gemela en la lengua que ha leído.
En cada lengua uso los mismos conceptos para las cuatro: los que las cuatro empiezan bien.

D = media, en las cuatro lenguas, de [la gemela que la ha leído − la media de las otras tres].

Cada gemela está una vez en la diagonal y tres fuera, así que D no cambia si una gemela es mejor en todo ni si una lengua es más fácil que otra.
Intervalo del 95 % remuestreando conceptos, 20.000 veces. Si una lengua se queda con menos de 15 conceptos comunes, sale de la tabla junto con su gemela.

## Qué espero

- G0. Comprobación: en cada lengua, la que más acierta es la que la ha leído.
- G1. **La que importa.** En AGUANTE, D queda por encima de cero en las dos familias, con todo su intervalo.
- G2. **La que decide.** En VENTAJA, D también queda por encima de cero en las dos familias. Es una apuesta: en el estudio 1, Latxa y Llama perdían casi la misma ventaja en euskera.
  Si se cumple G1 y no G2, leer una lengua hace ir más segura a la IA, pero se sigue apoyando igual en el inglés. Y habría que decirlo también en el estudio 1.
- G3. Control: si en vez de la palabra inglesa quito la inglesa de otro concepto, D se queda en menos de la mitad.
- G4. El inglés no desaparece: en la diagonal, lo máximo que se lee en inglés por dentro es al menos el 80 % de lo que se lee en la original.

## Sin predicción

- Cuánto gana cada una en su lengua y cuánto pierde en las otras, frente a la original.
- Qué lengua ayuda a cuál: si leer gallego sirve en español y leer euskera no.
- Soltando al 95 % de las capas, y con el crucigrama en español.
- En la familia Qwen, qué pasa con la palabra china.

## Repetición

Si da tiempo, la misma cuenta con otra familia de gemelas de HiTZ, Llama 2 7B, que tiene su ficha sin completar. No cuenta para G1 ni G2, pero se dará salga lo que salga.
