# Plan del estudio 3: mezclas

Escrito el 23 de diciembre de 2026 a la 1:00, antes de medir ninguno de los ocho modelos.
Lo único que he abierto: la IA de solo inglés, con 22 palabras, para comprobar que el programa lee este formato. Vi sus aciertos
(9 de cada 100 en el crucigrama en español) y no miré lo que pierde.

## La pregunta

En el estudio 2, leer una lengua después de aprender casi no soltaba a la IA del inglés. Queda la otra mitad:
¿y si la lengua se lee desde el principio? ¿Una IA que se entrena desde cero con menos inglés depende menos del inglés por dentro?

## Las mezclas

OpenEuroLLM ha publicado la misma IA entrenada desde cero seis veces: 2.150 millones de parámetros, 24 capas, el vocabulario de
Gemma 3 y 4 billones de fichas de las mismas fuentes. Solo cambia el reparto entre inglés (con código y mates) y otras 35 lenguas:

| Modelo | Inglés, código y mates | Español |
|---|---|---|
| `datamix-2b-en` | 100 % | 0 % |
| `datamix-2b-90-10` | 90 % | menos del 2 % |
| `datamix-2b-80-20` | 80 % | 3,1 % |
| `datamix-2b-70-30` | 70 % | 4,7 % |
| `datamix-2b-60-40` | 60 % | 6,2 % |
| `datamix-2b-50-50` | 50 % | 7,8 % |

Los porcentajes de español salen de los gráficos de cada ficha. Hay también dos de 9.000 millones de parámetros y 32 capas,
`datamix-9b-80-20` y `datamix-9b-60-40`, con las mismas mezclas que sus hermanas pequeñas. Y puntos intermedios del entrenamiento.

## Qué hago

Es la medida del estudio 2 sin cambiar nada (`codigo/mezclas.py` es `codigo/gemelas.py` con la opción de abrir puntos intermedios).
Cada modelo escribe las 171 palabras en euskera, catalán, gallego y español, traduciendo del francés, y resuelve el crucigrama en español.
Le borro por dentro la palabra inglesa desde la entrada y lo suelto al 85 % y al 95 % de las capas. Controles: la palabra inglesa de
otro concepto y la francesa.

La medida principal es la del final del estudio 2, la que separó a ALIA: crucigrama en español, soltando al 95 % de las capas.
Lo que pierde cada respuesta que el modelo acierta: cuánto baja log(p / (1 − p)) de su primera ficha. Se cuenta también como
«sus opciones se dividen entre» exp(lo que pierde de media).

Las cuentas están en `taller/mezclas.py`, escritas y probadas con datos falsos antes de medir. Intervalos del 95 % remuestreando
conceptos, 20.000 veces. Cada comparación usa solo los conceptos que aciertan todos los modelos que entran en ella.
Si quedan menos de 15, no se hace (en M1 y M2, la 80-20 sustituye a la 90-10).

## Qué espero

- M0. Comprobación: la 50-50 acierta más que la 90-10 en el crucigrama en español.
- M1. Por dentro se lee menos la palabra inglesa en la 50-50 que en la 90-10 (lo máximo entre capas, de media).
- M2. **La que decide.** Sin la palabra inglesa, la 90-10 pierde más que la 50-50, con todo el intervalo por encima de cero.
  Si falla, leer más español desde el principio tampoco suelta del inglés, por lo menos hasta la mitad.
- M3. **Aun así queda inglés.** En la 50-50, borrar la palabra inglesa hace más daño que borrar la francesa, con todo el intervalo por encima de cero.
- M4. Crecer no suelta por sí solo: con la misma mezcla, la de 9.000 millones pierde lo mismo que la de 2.150 (el intervalo de la
  diferencia toca el cero, en 80-20 y en 60-40). Es lo que pasó entre Llama 8B y Llama 70B.

## Sin predicción

- La tendencia con las cinco que leen otras lenguas: cuánto cambia lo que pierde por cada 10 puntos de inglés.
- La de solo inglés, si acierta bastantes palabras en español.
- Las traducciones al catalán, al gallego y al euskera, que en todas las mezclas tienen menos del 1 %.
- La medida al 85 % y la traducción del francés al español.
- Comparar con lo que pierden por respuesta igual de segura, como en el estudio 2.
- Cuándo aparece el inglés durante el entrenamiento: la 50-50 y la 90-10 en los puntos intermedios 10.000, 50.000, 100.000,
  250.000 y 500.000 de 953.675.
- Dónde quedan frente a ALIA y las del primer estudio. Son IA distintas en muchas cosas: solo para situarlas.
