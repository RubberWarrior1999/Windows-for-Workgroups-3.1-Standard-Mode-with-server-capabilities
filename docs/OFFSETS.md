# Instrucciones, offsets y procedencia

Los offsets empiezan en cero. Los rangos de las tablas incluyen ambos extremos. Se distinguen los offsets de archivo, los de segmento NE y las posiciones en disco. Las líneas de configuración se refieren a archivos DOS con CRLF, no a la posición que ocupa el texto en una página web.

## Código de Microsoft

**Cero instrucciones sustituidas** en los componentes de WfW 3.1 usados por el escritorio p8. Se compararon las dos imágenes de primera carga, las rutas de sus manifiestos y los bytes de los originales expandidos. De las 41 rutas del grupo `wfw31` en [components.json](../components.json), 40 coinciden directamente con el archivo de origen y una es WIN.COM. PRINTMAN.EXE figura en dos rutas. No son 41 binarios distintos.

WIN.COM se forma por concatenación. Su tamaño es 53 096 bytes. El verificador coteja el SHA-256 de cada pieza y el del archivo terminado.

| Origen | Inicio | Final | Bytes | Transformación |
|---|---:|---:|---:|---|
| WIN.CNF | 0000h | 3EEFh | 16 112 | Copia exacta |
| VGALOGO.LGO | 3EF0h | 43EFh | 1 280 | Copia exacta |
| VGALOGO.RLE | 43F0h | CF67h | 35 704 | Copia exacta |

Se conserva `WIN /S`. No se alteran KRNL286, DOSX, GDI, USER, COMM, MSNET, TTY ni el Administrador de archivos. HIMEM.SYS procede del perfil de arranque DOS del banco y se verifica en `dos_net`. Su hash difiere del suministrado en el juego WfW 3.1. No se le aplica un parche. La publicación la proporciona el servidor DOS instalado por el usuario.

## Cambio binario aislado del ensayo 030 al 035

El único cambio de fuente entre p10 y p11 del cliente propio [W31TEST.C, línea 176](../tests/W31TEST.C#L176) es `pump(3200);` → `pump(14000);` tras ordenar imprimir. En ambos nodos el ejecutable NE ocupa 6 896 bytes. Los dos bytes que difieren son el inmediato de MOV. Se cotejó todo el archivo en cada estación por separado. A y B tienen cabeceras NODE.H diferentes.

| Offset en W31TEST.EXE | Segmento lógico | p10 | p11 | Instrucción |
|---|---|---|---|---|
| 0A3Fh–0A41h | 0001:093B | B8 80 0C | B8 B0 36 | MOV AX,0C80h → MOV AX,36B0h |
| 0A42h–0A43h | 0001:093E | 31 D2 | 31 D2 | XOR DX,DX |
| 0A44h–0A46h | 0001:0940 | E8 56 F7 | E8 56 F7 | CALL cerca a 0001:0099 |

El primer segmento empieza en 0104h. El inmediato de 16 bits en orden little endian está en **0A40h–0A41h**, segmento 0001:093C–093D. DX:AX contiene el plazo en milisegundos. El desplazamiento relativo F756h lleva de 0943h a 0099h. El bucle despacha mensajes mientras consulta GetTickCount. El cambio no demuestra un plazo mínimo universal ni modifica el servicio de impresión. Este cliente no se instala en p8 ni en los disquetes.

Para reconstruir las dos variantes por nodo, `python -B verify.py RUTA_IMG --watcom C:\WATCOM` compila cuatro veces, valida [los cuatro SHA-256](../tests/variants.json), lee la cabecera NE y compara cada byte. El campo e_lfanew se lee en 003Ch. Dentro de la cabecera NE, +22h identifica la tabla de segmentos y +32h el desplazamiento de alineación. La primera palabra de la tabla desplazada a la izquierda según la alineación da 0104h. Estos valores describen esas compilaciones exactas.

## Evolución del código propio

| Etapa | Modificación y motivo |
|---|---|
| p1 → p2 | Añadir la base local WFWSYS.CFG compatible con NET.EXE resolvió el error 2. |
| p3, p4 y p5 | Se probó el escritorio de Program Manager, se añadió el inicio de sesión normal antes de conectar y se combinaron ambas preparaciones. |
| p6 | La apertura directa prueba `_lopen("LPT2:",OF_WRITE)` y, si falla, `_lopen("LPT2",OF_WRITE)`. Para GDI se conserva `CreateDC("TTY","Generic / Text Only","LPT2:",NULL)`. |
| p6 → p7 | Línea 114. Se quitó el argumento H:\ de WinExec para WINFILE.EXE. La interfaz intentaba ejecutar la ruta. |
| p8 | Perfil interactivo sin W31TEST. Se compiló SHARECHK, se añadió Remote Letter al grupo y se seleccionó WGSTART en el primer run. |
| p7 → p9 → p10 | Desde la línea 133 se coteja la carta. A partir de la 139 se reenumera el control Edit visible y se compara GetWindowText con WM_GETTEXT. La segunda lectura recuperó los 78 bytes. |
| p10 → p11 | Se amplió la espera del cliente de laboratorio. Véase la tabla de instrucciones. |

Las variantes anteriores que cambian el flujo y el tamaño se describen por código fuente. No se han convertido en listas de bytes para aplicar sobre otros ejecutables.

## Configuración y lote

| Archivo | Offset en p8 | Offset en el complemento | Clave o valor |
|---|---:|---:|---|
| WINDOWS\SYSTEM.INI | 0008h | 0008h | shell=PROGMAN.EXE |
| WINDOWS\SYSTEM.INI | 005Ah | 005Ah | network.drv=msnet.drv |
| WINDOWS\SYSTEM.INI | 00E6h | 00E6h | mouse.drv=nomouse.drv |
| WINDOWS\WIN.INI | 0012h | 0012h | run=WGSTART.EXE en la primera carga |
| WINDOWS\WIN.INI | 002Dh | 002Dh | Spooler=no |
| WINDOWS\WIN.INI | 0048h | 0048h | device=Generic / Text Only,TTY,LPT2: |
| WINDOWS\WIN.INI | 0959h | 021Ch | [devices] Generic / Text Only=TTY,LPT2: |
| WINDOWS\WIN.INI | 098Ah | 024Dh | [PrinterPorts] Generic / Text Only=TTY,LPT2:,15,45 |
| NET\PROTOCOL.INI | 015Ch | 015Ch | INTERRUPT=3 |
| NET\PROTOCOL.INI | 0169h | 0169h | IOBASE=0x300 |

En GO286.BAT generado para ambas estaciones, el inicio del redirector está en 014Dh, el del servidor en 017Ch, las altas LAB y PRN286 en 0264h y 0362h, NET LOGON interactivo en 0417h, los dos NET USE en 0520h y 0555h, WIN /S en 059Fh y las desconexiones normales en 05B0h y 05E6h. Editar las claves por nombre si el perfil difiere. Nunca escribir por offset sobre otro INI.

## Estructura del disco

| Posición física | Uso |
|---|---|
| HDD 01BEh | Entrada MBR de 16 bytes. Partición activa tipo 06h. Inicio LBA en 01C6h y tamaño en 01CAh. |
| HDD 7E00h | VBR en LBA 63. Se compara el BPB de +0Bh a +23h y se conserva el sector de la plantilla. |
| HDD 8000h y 10000h | FAT16 primera y segunda en LBA 64 y 128. |
| HDD 18000h y 18020h | Primeras entradas raíz, IO.SYS y MSDOS.SYS. Atributo 07h en +0Bh. Primer clúster en +1Ah. |
| HDD 1C000h | Inicio del clúster 2, IO.SYS. Para n ≥ 2, offset = 1C000h + (n − 2) × 800h. |
| IMG de datos 0200h y 1400h | Dos tablas FAT12 de 9 sectores. |
| IMG de datos 2600h y 4200h | Raíz de 224 entradas y comienzo de datos. El sector inicial lleva CD 18 EB FC en 003Eh, retorno a BIOS sin cargador DOS. |

El constructor [fat16.py](../fat16.py) usa dos nombres temporales para ordenar los archivos de arranque. [build.py](../build.py) restaura los nombres, verifica las entradas, exige IO.SYS en el clúster 2 y relee el sistema completo. [verify.py](../verify.py) recorre las cadenas FAT12, comprueba ambas tablas, detecta cruces y contrasta los archivos con la generación determinista.
