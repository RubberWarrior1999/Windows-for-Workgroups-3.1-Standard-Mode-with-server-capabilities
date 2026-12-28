# Windows for Workgroups 3.1 Standard Mode with server capabilities

**80286 · 12.5 MHz · 8 MiB · MS-DOS 6.22 · WfW 3.1 English**

Two isolated 286 guests can share files and print to each other while running `WIN /S`. The DOS server exports a test directory and a printer on each machine. Windows uses its original MSNET and TTY drivers. The two data floppies contain our utilities, examples and test documents. Bring your own DOS, Windows and compatible DOS networking installation. Keep the test segment disconnected from other networks.

[Download the two add-on floppies](W31KIT.zip) · [Installation / instalación](docs/INSTALACION.md) · [Offsets](docs/OFFSETS.md) · [Test evidence](docs/PRUEBAS.md)

| Escritorio del 286 | A lee la carta de B |
|---|---|
| ![Grupo Workgroups 286 en Program Manager](docs/step0.png) | ![Carta de B en el Bloc de notas de A](docs/step2.png) |

## Qué hace la mejora

Cada equipo ofrece `C:\LAB` como `LAB` y su impresora de texto `LPT1` como `PRN286`. El otro equipo los utiliza mediante `H:` y `LPT2:`. Se publica desde DOS antes de entrar en Windows. Se puede abrir, guardar e imprimir desde las aplicaciones Win16 originales. La interfaz de Windows no administra las publicaciones.

- [SHARECHK.C](src/SHARECHK.C) interpreta la salida inglesa de `NET SHARE` para evitar altas duplicadas al reiniciar.
- [WGSTART.C](src/WGSTART.C) crea el grupo **Workgroups 286** mediante DDE en un perfil nuevo. Incluye File Manager, Print Manager, Notepad y Remote Letter.
- [GO286.BAT](src/GO286.BAT) prepara la red, pide iniciar sesión, conecta el otro equipo, ejecuta Windows y desmonta las conexiones de cliente. Las plantillas se personalizan al construir las imágenes.
- [W31TEST.C](tests/W31TEST.C) es un instrumento de regresión independiente. Los disquetes de uso normal lo omiten.

## Empezar

1. Descarga [W31KIT.zip](W31KIT.zip) y extráelo. Son dos disquetes de datos FAT12 de 1,44 MB. Usa **A** para R7A y **B** para R7B. Ambos se montan en la disquetera A: de su máquina.
2. Desde la raíz del código, ejecuta `python -B verify.py RUTA_DE_LOS_IMG`. Comprueba los [SHA-256](docs/floppies.json).
3. Sigue la [guía](docs/INSTALACION.md). El constructor privado admite originales expandidos y una plantilla de disco DOS. No distribuyas el disco resultante.

**Alcance.** Se probaron dos máquinas emuladas con su configuración de laboratorio. Las imágenes para distribución se verificaron fuera de la VM. Se retiró el inicio de sesión automatizado, se abreviaron las preferencias de Windows y se añadió un arranque manual. Falta repetir el ensayo entre dos invitados con estas diferencias. La impresora fue emulada. El perfil es mínimo y solo admite el conjunto de archivos indicado en [components.json](components.json).

## Reproducir y auditar

```text
python -B build.py ..\kit --watcom C:\WATCOM
python -B verify.py ..\kit --watcom C:\WATCOM
```

Python 3.10 o posterior. El compilador de referencia es Open Watcom 2.0 beta del 5 de diciembre de 2026 para Windows x64, con destino DOS y Windows de 16 bits. Si dispones de los disquetes puedes extraer las dos utilidades y usar `--tools` en lugar de compilar. Los hashes fijan la versión exacta.

Consulta los [17 intentos](docs/runs.csv), los [resultados por dirección](docs/results.json) y la [comparación de instrucciones](docs/OFFSETS.md). No se modificó el código de los ejecutables de Microsoft. Este trabajo es específico de **WfW 3.1**.
