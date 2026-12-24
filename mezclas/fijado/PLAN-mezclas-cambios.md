# Cambios técnicos del estudio 3, después de fijar el plan

1:32 del 23 de diciembre. Las seis de 2.150 millones ya estaban medidas. Las dos de 9.000 millones no se pudieron abrir: su fichero
de pesos, de 17,7 GB, no se podía proyectar en memoria con el sistema por defecto («Cannot allocate memory»).
Cambio en `codigo/motor.py`: los ficheros `.bin` se proyectan compartidos (`torch.serialization.set_default_mmap_options(mmap.MAP_SHARED)`).
Solo cambia cómo se leen los pesos del disco, no la medida ni las cuentas. Huella nueva de `codigo/motor.py`:
56caa58f4b54d73d5736bfeacc02267c826423bc7dd742427be0073a23cb7272
