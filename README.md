# Agente Autónomo CLI con Ollama y Docker

Agente autónomo de línea de comandos desarrollado en Python que interpreta especificaciones técnicas en formato Markdown (`.md`), planifica tareas mediante un modelo de lenguaje local en **Ollama**, genera código, lo ejecuta dentro de contenedores aislados de **Docker** y aplica ciclos de autocorrección automática cuando detecta fallos.

---

## Flujo de Ejecución

1. **Parseo de Especificación (`SpecParser`):** Lee el archivo `.md` y extrae el título, descripción y requerimientos estructurados.
2. **Planificación (`OllamaClient`):** Envía la especificación a Ollama (`gemma4:12b`) con reglas estrictas de salida en JSON para generar un plan paso a paso limitado a las habilidades registradas.
3. **Ejecución de Habilidades (`Agent`):**
   - `write_file`: Genera y escribe el código fuente solicitado en el workspace.
   - `docker_executor`: Monta el directorio del archivo en un contenedor aislado (`python:3.10-slim`), ejecuta el script y captura los logs y códigos de salida.
   - `ast_analyzer`: Realiza análisis estático de sintaxis y estructura mediante el árbol de sintaxis abstracta (AST) de Python.
4. **Autocorrección (`Self-Correction`):** Si una ejecución devuelve un código de salida distinto de cero o falla una validación, el agente envía el error al LLM, actualiza el archivo con el código corregido y reintenta el paso.

---

## Estructura del Proyecto

```text
agente-cli-docker/
├── core/
│   ├── agent.py             # Orquestador principal y bucle de ejecución/autocorrección
│   ├── models.py            # Modelos de datos (Spec, Plan, PlanStep, SkillResult)
│   └── parser.py            # Parser de especificaciones Markdown
├── skills/
│   ├── ast_analyzer.py      # Habilidad de análisis estático AST
│   ├── base.py              # Clase base para habilidades del agente
│   ├── docker_executor.py   # Habilidad de ejecución en contenedores Docker
│   └── file_operations.py   # Habilidad de escritura de archivos
├── specs/
│   └── test_docker.md       # Especificación de prueba de integración con Docker
├── tests/
│   └── test_parser.py       # Pruebas unitarias del parser
├── utils/
│   ├── docker_utils.py      # Gestión de contenedores y volúmenes con Docker SDK
│   └── llm_client.py        # Cliente HTTP para generación de planes y correcciones con Ollama
├── main.py                  # Punto de entrada de la CLI
├── pyproject.toml           # Configuración del proyecto
└── requirements.txt         # Dependencias de Python

```
## Requisitos Previos

- **Python 3.10+** y **Git** instalados.
- **Ollama** ejecutándose localmente (`http://localhost:11434`) con el modelo `gemma4:12b` (recomendado contar con al menos 16 GB de RAM u 8 GB de VRAM):
  ```bash
  ollama pull gemma4:12b
  ```
- **Docker Desktop** activo con la imagen base descargada:
  ```bash
  docker pull python:3.10-slim
  ```
