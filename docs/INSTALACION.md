# Instalar el complemento en dos 286

## Preparación común

Trabaja sobre dos copias desechables y conserva una copia apagada de cada instalación. Usa un segmento virtual privado entre las dos tarjetas, sin puente, NAT, Internet, carpetas personales ni otros equipos. El lote publica dos recursos con acceso completo. No uses cuentas ni contraseñas reales. No conectes este banco a una red de producción.

| Parámetro | R7A | R7B |
|---|---|---|
| Disquete en A: | W31KIT-A.img | W31KIT-B.img |
| MAC de laboratorio | 00:00:D8:4A:CE:BC | 00:00:D8:4A:CE:BD |
| H: | `\\R7B\LAB` | `\\R7A\LAB` |
| LPT2: | `\\R7B\PRN286` | `\\R7A\PRN286` |
| Carta abierta | WFW31_DESKTOP_B | WFW31_DESKTOP_A |
| Guardar como | `H:\FROMA.TXT` | `H:\FROMB.TXT` |

Perfil de referencia por invitado en 86Box de laboratorio: 80286 a 12,5 MHz efectivos, 8 MiB, VGA, teclado US, NOMOUSE.DRV, NE2000 a 300h IRQ 3 y una impresora de texto emulada en LPT1. Desactiva cualquier otro dispositivo que use esa IRQ en la copia de prueba. Usa NetBEUI y los ajustes de [PROTOCOL.INI](../src/PROTOCOL.INI). Las carpetas de salida de impresión de cada invitado deben ser distintas.

Reúne MS-DOS 6.22, WfW 3.1 en inglés y una instalación DOS de red que proporcione el redirector completo y el servidor de archivos e impresión de 16 bits. El cliente por sí solo no basta. [components.json](../components.json) identifica con SHA-256 los archivos exactos. En particular, el NET.EXE utilizado tiene SHA-256 `875e5bed26acadd27b95cd4f5194a5954ef6aa50989d82ab2d9f7f36a79c6074`. Usa la configuración WFWSYS.CFG creada por tu instalación de servidor compatible. No la copies de otra identidad. El proyecto no incluye esa base, cuentas, medios, sectores de arranque ni instaladores de terceros.

## Opción 1 · Dos disquetes de complemento

1. Prepara dos instalaciones limpias con `C:\NET`, `C:\WINDOWS`, `C:\WINDOWS\SYSTEM` y `C:\SHARE.EXE`. Deja libres H: y LPT2:. Quita el inicio automático de Windows, SHARE y la red **solo en las copias de prueba**. El lote los inicia en orden.
2. Configura el servidor y el redirector de cada máquina con el instalador de red propio. Usa un perfil nuevo por estación. Comprueba estas claves de `C:\NET\SYSTEM.INI`. En B cambia R7A por R7B. Mantén los demás valores apropiados de tu instalación.
   
```ini
[network]
computername=R7A
workgroup=WORKGROUP
lanroot=C:\NET
filesharing=Yes
printsharing=Yes
preferredredir=full
autostart=full
autologon=no
reconnect=no
maxconnections=4
EnableSharing=Yes
AutoSharePrinters=Yes

[network drivers]
netcard=ne2000.dos
transport=*netbeui,ndishlp.sys
devdir=C:\NET
LoadRMDrivers=Yes
```

3. Arranca DOS desde C:. Inserta el disquete correspondiente en A: y lee `TYPE A:\README.TXT`. Ejecuta `A:\INSTALL.BAT`. Comprueba que se crearon `C:\LAB`, los datos de prueba, `C:\SHARECHK.EXE`, `C:\WINDOWS\WGSTART.EXE` y `C:\GO286.BAT`. El instalador se detiene si ya hay datos en los destinos protegidos. Un error de copia puede dejar archivos parciales. Restaura el disco limpio antes de repetir.
4. Compara manualmente los ejemplos del disquete con las rutas siguientes. No reemplaces una configuración en uso. El primer arranque requiere un perfil sin grupos ni entradas pendientes en `run=`. El inicializador vacía esa clave completa al terminar.

| Ejemplo en A: | Destino en la copia | Ajuste esencial |
|---|---|---|
| CONFIG.TXT | C:\CONFIG.SYS | HIMEM, DOS=LOW, FILES=60, BUFFERS=10, LASTDRIVE=Z, IFSHLP |
| PROTOCOL.INI | C:\NET\PROTOCOL.INI | NE2000, NetBEUI, 10 sesiones y 12 NCB |
| WINBOOT.INI | C:\WINDOWS\SYSTEM.INI | shell=PROGMAN.EXE, network.drv=msnet.drv, drivers=mmsystem.dll |
| WIN.INI | C:\WINDOWS\WIN.INI | run=WGSTART.EXE, Spooler=no, TTY en LPT2: en las tres entradas |
| PROGMAN.INI | C:\WINDOWS\PROGMAN.INI | sección Groups vacía antes de crear el grupo |

5. Retira el disquete y reinicia. Continúa con «Uso en pareja».

## Opción 2 · Generar discos duros privados

El constructor forma dos sistemas mínimos a partir de archivos que proporciona el usuario. No instala ni extrae software comercial. Usa Python 3.10+ sin `-O`. Coloca las entradas y salidas fuera del repositorio.

- `D:\W31` contiene los archivos expandidos de WfW 3.1 en un único directorio, con sus nombres finales. Se usa el nombre base de cada entrada de `wfw31`, salvo WIN.COM, que se construye con las tres entradas de `loader`.
- `D:\DOS-A` y `D:\DOS-B` reproducen las rutas de `dos_net` de cada instalación. Añade `NET\SYSTEM.INI` y `NET\WFWSYS.CFG` de la estación respectiva. Los dos se mantienen privados. Utiliza perfiles nuevos sin listas de contraseñas. El constructor comprueba las claves principales y que la base exista, pero no valida internamente esa base.
- `D:\BASE.img` es una plantilla propia de DOS 6.22 ya arrancable con una sola partición FAT16 activa tipo 06h. Geometría 65 cilindros, 16 cabezas y 63 sectores por pista, 33 546 240 bytes. Inicio LBA 63, 65 457 sectores de volumen, 512 bytes por sector, cuatro sectores por clúster, uno reservado, dos FAT de 64 sectores y 512 entradas raíz. El programa reutiliza únicamente MBR y VBR del modelo. Rechaza geometrías incompatibles.
- `D:\TOOLS` contiene SHARECHK.EXE y WGSTART.EXE extraídos de cualquiera de los disquetes, o sustituye `--tools D:\TOOLS` por `--watcom C:\WATCOM`.

```text
python -B build.py D:\OUT-A --tools D:\TOOLS --node A --template D:\BASE.img --windows D:\W31 --dos D:\DOS-A
python -B build.py D:\OUT-B --tools D:\TOOLS --node B --template D:\BASE.img --windows D:\W31 --dos D:\DOS-B
```

Las carpetas de salida deben ser nuevas. Usa copias de PRIVATE-A.img y PRIVATE-B.img con la geometría indicada. Ya contienen los complementos. No ejecutes INSTALL.BAT. Guarda los sistemas completos en privado.

## Uso en pareja

1. Desde un arranque limpio ejecuta `C:\GO286.BAT` una vez en cada estación. Comprueba el aislamiento y continúa. Responde a `NET LOGON` con tu identidad local de prueba, sin guardar la contraseña.
2. Espera a que ambas estaciones enumeren LAB de tipo Disk y PRN286 de tipo Print. Verifica también sus destinos. SHARECHK comprueba nombre y tipo, no sustituye la inspección de rutas y permisos. Continúa en ambas para montar los recursos y entrar con `WIN /S`.
3. En **Workgroups 286**, abre **Remote Letter**, comprueba el identificador del otro equipo y elige **File → Print**. Espera a que el receptor complete el trabajo. Usa **File → Save As** con el nombre de la tabla. Comprueba los bytes en el otro disco cuando esté cerrado. No montes simultáneamente el mismo sistema de archivos en el anfitrión.
4. Cierra los documentos y sal normalmente de Windows en ambos. El lote quita LPT2: y H:. El servidor sigue en DOS. Comprueba `NET USE` y espera a que ambos clientes hayan desconectado. Sin archivos abiertos ni trabajos pendientes, usa `NET STOP SERVER` y `NET STOP` desde `C:\NET`. Si el servicio indica actividad, no fuerces el cierre.
5. Repite tras un arranque frío. Debe conservarse WG286.GRP. Ante un error, revisa el listado actual de recursos y `C:\GRPINIT.LOG`. Si la creación del grupo quedó incompleta o ya había recursos incompatibles, restaura ambas copias limpias. Conservar el disco de partida es el método de reversión.
