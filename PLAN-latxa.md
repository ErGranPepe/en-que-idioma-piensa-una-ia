# Añadido al plan: Latxa

Escrito el 22 de diciembre de 2026 a las 18:33, antes de medir Latxa y después de ver los demás modelos (Llama 8B y 70B, Qwen, Ministral, Salamandra y ALIA).

## Por qué

ALIA aguanta sin la palabra inglesa y Llama no. Mi sospecha es que depende de lo que han leído, pero ALIA y Llama se diferencian en todo lo demás.
Latxa (HiTZ, UPV/EHU) es Llama 3.1 8B que después ha leído 4.200 millones de fichas en euskera. Mismo punto de partida, misma forma, mismo vocabulario:
solo cambia la lectura.

## Qué espero

- L1. Al escribir en euskera (del francés, sin español ni inglés en el ejercicio), Latxa acierta más que Llama 8B, que acierta el 51,5 %.
- L2. **La que importa.** Al escribir en euskera, Latxa conserva más respuestas que Llama 8B sin la palabra inglesa.
  Medida: conceptos que empiezan bien los dos; se borra la palabra inglesa desde la entrada hasta la capa 27 de 32 (la del plan) y se resta, concepto a concepto.
  Se cumple si el intervalo del 95 % de la diferencia queda por encima de cero. Llama conserva 68 de cada 100 [58; 77].
- L3. En el crucigrama en español no debería cambiar mucho, porque no ha leído más español: la diferencia, borrando hasta la capa 30, a menos de 10 puntos.

Si L2 falla, lo que han leído después no basta para explicar la diferencia entre ALIA y Llama, y así lo contaré.
