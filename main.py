import typer
from core.agent import Agent
from core.parser import SpecParser
from core.models import Spec
from typing import Optional

app = typer.Typer(help="Spec-Driven Agentic CLI - Asistente de desarrollo autónomo")

@app.command()
def parse(path: str = typer.Argument(..., help="Ruta al archivo spec.md")):
    """
    Prueba el parser de especificaciones y muestra los datos extraídos.
    """
    try:
        spec = SpecParser.parse_file(path)
        typer.echo(f"Título: {spec.title}")
        typer.echo(f"Descripción: {spec.description}")
        typer.echo(f"Requerimientos detectados: {len(spec.requirements)}")
        for req in spec.requirements:
            typer.echo(f" - {req.id}: {req.title}")
    except Exception as e:
        typer.echo(f"Error al parsear: {e}", err=True)

@app.command()
def run(path: str = typer.Argument(..., help="Ruta al archivo spec.md")):
    """
    Inicia el bucle del agente para la especificación proporcionada.
    """
    try:
        agent = Agent()
        agent.run(path)
    except Exception as e:
        typer.echo(f"Error durante la ejecución del agente: {e}", err=True)

if __name__ == "__main__":
    app()
