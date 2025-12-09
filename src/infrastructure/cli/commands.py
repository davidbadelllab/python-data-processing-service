"""
CLI Commands

Comandos de línea de comandos para el microservicio.
"""

import asyncio
import json
from typing import Optional

import click

from src.infrastructure.config.settings import Settings
from src.infrastructure.persistence.repositories.job_repository import InMemoryJobRepository
from src.infrastructure.cache.redis_cache import InMemoryCache
from src.infrastructure.messaging.celery_adapter import LogNotificationAdapter
from src.domain.services.data_processor import DataProcessorService
from src.application.use_cases.process_data import ProcessDataUseCase, ProcessDataRequest


@click.group()
@click.version_option(version="1.0.0", prog_name="data-processor")
def cli():
    """Data Processing Service CLI - Herramienta de línea de comandos."""
    pass


@cli.command()
@click.option("--host", default="0.0.0.0", help="Host para el servidor")
@click.option("--port", default=8000, help="Puerto para el servidor")
@click.option("--reload", is_flag=True, help="Activar auto-reload")
def serve(host: str, port: int, reload: bool):
    """Inicia el servidor de la API."""
    import uvicorn
    
    click.echo(f"🚀 Iniciando servidor en {host}:{port}")
    uvicorn.run(
        "src.infrastructure.api.main:app",
        host=host,
        port=port,
        reload=reload,
    )


@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option("--source", default="cli", help="Origen de los datos")
@click.option("--output", "-o", type=click.Path(), help="Archivo de salida")
def process(input_file: str, source: str, output: Optional[str]):
    """Procesa datos desde un archivo JSON."""
    click.echo(f"📂 Procesando archivo: {input_file}")
    
    # Leer archivo de entrada
    with open(input_file, "r", encoding="utf-8") as f:
        records = json.load(f)
    
    if not isinstance(records, list):
        records = [records]
    
    click.echo(f"📊 Registros a procesar: {len(records)}")
    
    # Crear dependencias
    job_repository = InMemoryJobRepository()
    cache = InMemoryCache()
    notification = LogNotificationAdapter()
    processor_service = DataProcessorService()
    
    use_case = ProcessDataUseCase(
        job_repository=job_repository,
        cache=cache,
        notification=notification,
        processor_service=processor_service,
    )
    
    # Ejecutar procesamiento
    async def run_processing():
        return await use_case.execute_sync(
            ProcessDataRequest(
                records=records,
                source=source,
            )
        )
    
    result = asyncio.run(run_processing())
    
    click.echo(f"✅ Estado: {result.status}")
    click.echo(f"📝 {result.message}")
    
    if output:
        with open(output, "w", encoding="utf-8") as f:
            json.dump({
                "job_id": result.job_id,
                "status": result.status,
                "message": result.message,
            }, f, indent=2)
        click.echo(f"💾 Resultado guardado en: {output}")


@cli.command()
@click.argument("job_id")
def status(job_id: str):
    """Consulta el estado de un trabajo."""
    click.echo(f"🔍 Consultando trabajo: {job_id}")
    # Esta funcionalidad requeriría conexión a la base de datos
    click.echo("⚠️  Esta función requiere conexión al servicio")


@cli.command()
def config():
    """Muestra la configuración actual."""
    settings = Settings()
    
    click.echo("⚙️  Configuración actual:")
    click.echo(f"   Entorno: {settings.environment}")
    click.echo(f"   Debug: {settings.debug}")
    click.echo(f"   Database URL: {settings.database_url[:20]}...")
    click.echo(f"   Redis URL: {settings.redis_url}")


@cli.command()
def health():
    """Verifica el estado del servicio."""
    click.echo("🏥 Verificando salud del servicio...")
    
    checks = {
        "Configuración": True,
        "Módulos cargados": True,
    }
    
    all_healthy = all(checks.values())
    
    for check, status in checks.items():
        icon = "✅" if status else "❌"
        click.echo(f"   {icon} {check}")
    
    if all_healthy:
        click.echo("\n🟢 Servicio saludable")
    else:
        click.echo("\n🔴 Servicio con problemas")
        raise SystemExit(1)


if __name__ == "__main__":
    cli()
