# Prueba de ejecución de script en Docker

Descripción: Crear un script Python que permita inspeccionar su ejecución de 12 segundos dentro de Docker y confirmar que finaliza correctamente.

### REQ-01
Descripción: Generar el archivo `generated_code.py` con un script Python que importe `time`, imprima "Iniciando ejecucion en Docker...", espere 12 segundos con `time.sleep(12)` y al final imprima "Prueba de agente autónomo exitosa".
Criterios de Aceptación:
- Usar la habilidad write_file y generar el contenido del archivo a partir de esta especificación.
- Guardar el archivo en la raíz del workspace.
- El script debe ejecutar las dos impresiones y la espera en el orden especificado.

### REQ-02
Descripción: Ejecutar `generated_code.py` dentro del contenedor Docker llamado `agente-prueba-docker`.
Criterios de Aceptación:
- Usar la habilidad docker_executor con una imagen Python.
- Montar en el contenedor el directorio que contiene el archivo generado.
- Mostrar en consola la salida del script.
- Dejar el contenedor visible en Docker Desktop al finalizar.
