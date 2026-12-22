# Plan fijado antes de medir los modelos grandes

Fecha: 22 de diciembre de 2026. Este texto se escribió después de un piloto con Salamandra-2B y antes de
medir Salamandra-7B, ALIA-40B, Llama-3.1-8B, Qwen3-8B, Ministral-3-8B y Latxa-Llama-3.1-8B.

## Pregunta
Cuando un modelo resuelve algo en español, ¿pasa por el inglés? ¿Y en catalán, gallego y euskera?
¿El inglés que se ve por dentro sirve para algo o solo es una forma de leerlo?

## Datos
171 conceptos con su palabra en 9 idiomas (es, ca, gl, eu, en, fr, pt, it, de). Un crucigrama en español (pista -> palabra)
con cuatro ejemplos, sin inglés; el mismo en inglés; y traducción de palabras del francés al español, catalán, gallego y euskera.

## Medidas
1. LEER. Probabilidad media de la palabra en cada idioma, capa a capa, con la lente (capa intermedia -> vocabulario).
   Resumen: máximo de la curva inglesa y de cada idioma de control (fr, de, pt, it).
2. BORRAR. Se quita la palabra en un idioma desde la capa 0 hasta el 85 % de la profundidad y se deja seguir.
   Resumen: % de aciertos conservados. Referencia: borrar otra palabra inglesa cualquiera («azar»).
   Versión amplia: borrar a la vez las palabras de los 171 conceptos en un idioma (128 dimensiones).
3. TRASPLANTAR. Al estado del crucigrama en español para la palabra A se le suma la diferencia B - A medida en textos en
   inglés, euskera, catalán o gallego. Resumen: % de veces que contesta B en español. La capa se elige con la mitad de los
   conceptos y se mide en la otra mitad.
En 2 y 3 solo cuentan los casos que el modelo acertaba sin tocar nada. Intervalos del 95 % por remuestreo de conceptos.

## Predicciones
P1. LEER: el máximo del inglés será al menos 5 veces el de cualquier idioma de control, en los seis modelos.
P2. BORRAR: el inglés no será especial. Lo que se pierde al borrar la palabra inglesa (respecto a «azar») no superará en más
    de 5 puntos la media de lo que se pierde con francés, alemán, portugués e italiano, y será menor que con el español.
P3. TRASPLANTAR: el concepto sacado de textos en otro idioma hará contestar B en español al menos la mitad de las veces.
P4. En catalán, gallego y euskera la lente leerá más inglés que español, y borrar el español no hará más daño que borrar el inglés.
Si alguna falla, se cuenta igual.

## Descartado en el piloto
Quitar solo la dirección que separa el inglés de los demás idiomas: no cambia lo que lee la lente (11,9 % -> 11,2 %), así que no
sirve para comprobar nada.
