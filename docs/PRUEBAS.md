# Pruebas de archivos e impresión

## Qué se comprobó en los dos invitados

Se registraron [17 intentos](runs.csv) entre los casos 019 y 035. La columna closed corresponde al cierre de las instancias. El resultado funcional exige además los controles de contenido aplicables. Los [datos por dirección](results.json) conservan las longitudes, huellas y comprobaciones extraídas de los informes originales. No contienen los discos ni las capturas de paquetes completas.

| Caso | Perfil | Tramas cotejadas | Resultado |
|---|---|---:|---|
| 031 | p8 limpio | 162 | Creación del grupo, carta remota, impresión en ambas direcciones y salida a DOS |
| 033 | Arranque frío de los discos cerrados de 031 | 141 | Mismo grupo y destinos, reconexión y dos impresiones nuevas |
| 034 | p8 limpio | 215 | Guardar como desde ambos Bloc de notas y dos impresiones |
| 035 | p11 instrumental | 373 | Lectura, escritura, tres trabajos sucesivos por dirección y dos regresos a DOS |

Los tres primeros ensayos cotejaron 518 tramas y seis trabajos de Bloc de notas. Cada carta tiene 78 bytes. La salida de impresión contiene 319 bytes transportados y 379 bytes en la representación de la impresora de texto. Cada formato se compara con su propia referencia, incluidos la cabecera, el cuerpo y el pie Page 1.

| Guardado en B por A, caso 034 | Menú de impresión en A, caso 034 |
|---|---|
| ![FROMA.TXT en Notepad](step4.png) | ![File, Print](step6.png) |

En 034 A abrió la carta de B y guardó `H:\FROMA.TXT`. La solicitud y respuesta de escritura fueron las tramas 118 y 119. B hizo lo mismo con la carta de A en `H:\FROMB.TXT`, tramas 179 y 180. En ambos casos se exigió que el archivo no existiera antes, que hubiese creación SMB, que la escritura quedara confirmada y que los bytes del disco final coincidieran. Los SHA-256 están en `034.save` de [results.json](results.json).

En 035 A escribió 8 197 bytes y leyó 12 291. B escribió 12 291 y leyó 8 197. Para el byte i, empezando en cero, se usa `(53*i + i//13 + semilla) % 256` con semillas 21 para A y 99 para B. Las escrituras remotas usan ASENT.BIN y BSENT.BIN. Por emisor se cotejaron 33 bytes directos, 512 de GDI y 319 del Bloc de notas. El total de 864 bytes incluye avances de página en los offsets 32, 288, 544 y 863. GDI generó dos páginas de ocho líneas. No se ensayó una impresora física.

## Fallos que cambiaron el diseño

- **019.** Error 2 de configuración de seguridad. Se incorporó la base legítima de la instalación del servidor compatible. En 020 se enumeraron ambos recursos.
- **020–024.** Hubo interrupciones de supervisión y bloqueos de conexión. Se mantuvieron separados los fallos del banco y los del invitado. La preparación incorporó un inicio de sesión local explícito antes de NET USE.
- **025.** El observador exigía modo protegido también durante llamadas a DOS. Se registraron las transiciones y se comprobó el modo en las fronteras Win16, incluyendo GetWinFlags=0013h en el perfil de prueba.
- **026–029.** Se corrigieron la apertura directa de LPT2, el argumento de WINFILE y la lectura del control Edit. En la observación problemática GetWindowText dio cero mientras WM_GETTEXT recuperó la carta completa. El cliente exige coincidencia del cuerpo.
- **030.** Ambos invitados volvieron a DOS, pero faltó el pie completo en un receptor. Se conserva el negativo. En 035 se probó la espera ampliada descrita en [OFFSETS.md](OFFSETS.md).
- **032.** El observador leyó una marca antigua antes de la pantalla de preparación del arranque actual. En 033 esperó también al texto de ese arranque.

## Repetición recomendada

Para el escritorio utiliza la [guía en pareja](INSTALACION.md). Comprueba que ambos usuarios puedan leer el documento del otro, que los nombres remotos sean distintos, que la impresión termine por completo antes de desconectar y que el grupo sobreviva al reinicio. Conserva los discos cerrados y compara los archivos sin escribir en ellos. Un cuadro de diálogo o una captura por sí solos no prueban una transferencia.

Para el cliente instrumental utiliza **otro** par de copias nuevas y un perfil de Program Manager vacío. Elige NODEA.H o NODEB.H como NODE.H y compila en un directorio independiente con los encabezados Windows de Open Watcom. El comando de referencia es `wcl -bt=windows -ml -2 -w4 -we -fe=W31TEST.EXE W31TEST.C -l=windows`. Compara el archivo con [variants.json](../tests/variants.json). En esa copia sustituye la entrada inicial `run=WGSTART.EXE` por `run=W31TEST.EXE` y coloca el programa en WINDOWS. El cliente invoca WGSTART él mismo. No utilices documentos personales. Crea archivos de prueba, cierra aplicaciones y solicita salir de Windows.

Cuando ambos indiquen READY_F6 en W31.LOG, pulsa F6 en ambos antes del plazo de 155 segundos del invitado. Espera END_PASS en los dos, deja completar las salidas y pulsa F7 en ambos. Verifica el contenido en cada receptor. Para reproducir la certificación completa hacen falta además trazas de ambas tarjetas en el segmento de laboratorio y cotejo de las salidas LPT1. El paquete conserva resultados resumidos. El verificador local comprueba su coherencia con las muestras, sin volver a capturar tráfico.

## Alcance de la comprobación de la distribución

Se recompilaron las dos utilidades y los cuatro clientes p10/p11. Se comprobaron los hashes fijados y el cambio de dos bytes. Se reconstruyeron y leyeron las dos imágenes FAT12 y ambas variantes de disco duro en memoria. Frente a p8, cada árbol FAT16 conserva 65 archivos idénticos de los 67 previos. Cambian AUTOEXEC.BAT y WIN.INI y se añade GO286.BAT. La distribución exige inicio manual, no fija la fecha ni la hora y solicita el inicio de sesión sin datos incorporados. La receta rechazó NET.EXE alterado y configuración de identidad inválida.

Esta entrega no vuelve a certificar el arranque de las variantes generadas. Queda por ensayar INSTALL.BAT y la entrada interactiva con dos instalaciones nuevas, el reinicio de ambas y la repetición de 034. Solo p8 y p11 cuentan con las observaciones de invitado descritas arriba.
