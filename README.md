# 🏗️ Python Data Processing Microservice

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Clean Architecture](https://img.shields.io/badge/Clean-Architecture-00D9FF?style=for-the-badge)](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
[![Hexagonal](https://img.shields.io/badge/Hexagonal-Architecture-FF6B6B?style=for-the-badge)](https://alistair.cockburn.us/hexagonal-architecture/)
[![DDD](https://img.shields.io/badge/DDD-Domain_Driven-4CAF50?style=for-the-badge)](https://martinfowler.com/bliki/DomainDrivenDesign.html)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

> Microservicio empresarial de procesamiento de datos implementando Clean Architecture, Hexagonal Architecture y Domain-Driven Design (DDD).

---

## 🎯 ¿Qué es este proyecto?

Este microservicio demuestra la implementación de **patrones arquitectónicos avanzados** en Python para crear sistemas escalables, mantenibles y testeables. No es solo código funcional, es una **demostración de arquitectura de software profesional**.

### 💡 Propósito

- ✅ **Separación de responsabilidades** mediante capas bien definidas
- ✅ **Independencia de frameworks** - la lógica de negocio no depende de tecnologías específicas
- ✅ **Testeable** - cada capa puede testearse independientemente
- ✅ **Escalable** - fácil de extender y modificar
- ✅ **Mantenible** - código limpio y organizado

---

## 🏛️ Arquitectura

### Hexagonal Architecture (Ports & Adapters)

```mermaid
graph TB
    subgraph "External World"
        HTTP[HTTP API]
        CLI[CLI]
        Queue[Message Queue]
        DB[(Database)]
        Cache[(Redis)]
        ExtAPI[External APIs]
    end

    subgraph "Adapters Layer (Infrastructure)"
        HTTPAdapter[FastAPI Adapter]
        CLIAdapter[Click Adapter]
        QueueAdapter[Celery Adapter]
        DBAdapter[SQLAlchemy Adapter]
        CacheAdapter[Redis Adapter]
        APIAdapter[HTTP Client Adapter]
    end

    subgraph "Ports Layer (Application)"
        InputPort[Input Ports]
        OutputPort[Output Ports]
    end

    subgraph "Domain Layer (Core)"
        UseCases[Use Cases]
        Entities[Entities]
        ValueObjects[Value Objects]
        DomainServices[Domain Services]
    end

    HTTP --> HTTPAdapter
    CLI --> CLIAdapter
    Queue --> QueueAdapter

    HTTPAdapter --> InputPort
    CLIAdapter --> InputPort
    QueueAdapter --> InputPort

    InputPort --> UseCases
    UseCases --> Entities
    UseCases --> DomainServices
    UseCases --> OutputPort

    OutputPort --> DBAdapter
    OutputPort --> CacheAdapter
    OutputPort --> APIAdapter

    DBAdapter --> DB
    CacheAdapter --> Cache
    APIAdapter --> ExtAPI

    style Domain Layer fill:#4CAF50,stroke:#2E7D32,stroke-width:3px
    style Ports Layer fill:#FF9800,stroke:#E65100,stroke-width:2px
    style Adapters Layer fill:#2196F3,stroke:#0D47A1,stroke-width:2px
```

---

## 📁 Estructura del Proyecto

```
python-data-processing-service/
│
├── src/
│   ├── __init__.py
│   │
│   ├── domain/                           # 🎯 CORE - Lógica de Negocio
│   │   ├── __init__.py
│   │   ├── entities/                     # Entidades del dominio
│   │   │   ├── __init__.py
│   │   │   ├── data_record.py
│   │   │   └── processing_job.py
│   │   ├── value_objects/                # Value Objects
│   │   │   ├── __init__.py
│   │   │   ├── job_id.py
│   │   │   └── job_status.py
│   │   ├── services/                     # Domain Services
│   │   │   ├── __init__.py
│   │   │   └── data_processor.py
│   │   └── exceptions/                   # Domain Exceptions
│   │       ├── __init__.py
│   │       └── domain_exceptions.py
│   │
│   ├── application/                      # 🔌 PORTS - Casos de Uso
│   │   ├── __init__.py
│   │   ├── use_cases/                    # Use Cases
│   │   │   ├── __init__.py
│   │   │   ├── process_data.py
│   │   │   ├── get_job_status.py
│   │   │   └── cancel_job.py
│   │   ├── ports/                        # Interfaces (Ports)
│   │   │   ├── __init__.py
│   │   │   ├── input/                    # Input Ports
│   │   │   │   ├── __init__.py
│   │   │   │   └── data_processor_port.py
│   │   │   └── output/                   # Output Ports
│   │   │       ├── __init__.py
│   │   │       ├── job_repository_port.py
│   │   │       ├── cache_port.py
│   │   │       └── notification_port.py
│   │   └── dto/                          # Data Transfer Objects
│   │       ├── __init__.py
│   │       └── job_dto.py
│   │
│   ├── infrastructure/                   # 🔧 ADAPTERS - Implementaciones
│   │   ├── __init__.py
│   │   ├── api/                          # API REST (FastAPI)
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── dependencies.py
│   │   │   └── routers/
│   │   │       ├── __init__.py
│   │   │       └── jobs.py
│   │   ├── cli/                          # CLI (Click)
│   │   │   ├── __init__.py
│   │   │   └── commands.py
│   │   ├── persistence/                  # Database Adapters
│   │   │   ├── __init__.py
│   │   │   ├── database.py
│   │   │   ├── models/
│   │   │   │   ├── __init__.py
│   │   │   │   └── job_model.py
│   │   │   └── repositories/
│   │   │       ├── __init__.py
│   │   │       └── job_repository.py
│   │   ├── cache/                        # Cache Adapter (Redis)
│   │   │   ├── __init__.py
│   │   │   └── redis_cache.py
│   │   ├── messaging/                    # Message Queue Adapter
│   │   │   ├── __init__.py
│   │   │   └── celery_adapter.py
│   │   └── config/                       # Configuration
│   │       ├── __init__.py
│   │       └── settings.py
│   │
│   └── shared/                           # 🛠️ Shared Kernel
│       ├── __init__.py
│       ├── logger.py
│       ├── exceptions.py
│       └── utils.py
│
├── tests/                                # Tests
│   ├── __init__.py
│   ├── unit/                             # Unit Tests
│   │   ├── domain/
│   │   └── application/
│   ├── integration/                      # Integration Tests
│   └── e2e/                              # End-to-End Tests
│
├── docker/
│   └── Dockerfile
│
├── .env.example
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## ✨ Principios Implementados

### SOLID Principles

| Principio | Implementación |
|-----------|----------------|
| **S**ingle Responsibility | Cada clase tiene una única razón para cambiar |
| **O**pen/Closed | Abierto para extensión, cerrado para modificación |
| **L**iskov Substitution | Las implementaciones son intercambiables |
| **I**nterface Segregation | Interfaces específicas, no genéricas |
| **D**ependency Inversion | Dependencias en abstracciones, no en concreciones |

### Clean Architecture Layers

```python
# ❌ MAL - Dependencia directa en infraestructura
class ProcessDataUseCase:
    def execute(self, data):
        # Dependencia directa en SQLAlchemy
        db = SessionLocal()
        db.add(JobModel(data=data))

# ✅ BIEN - Dependency Inversion
class ProcessDataUseCase:
    def __init__(self, repository: JobRepositoryPort):
        self.repository = repository  # Depende de abstracción

    def execute(self, data):
        job = ProcessingJob(data=data)
        self.repository.save(job)  # No sabe SI es SQL, Mongo, etc.
```

---

## 🚀 Características

### 🎯 Domain Layer (Core)

- ✅ **Entities** - Objetos con identidad
- ✅ **Value Objects** - Objetos inmutables sin identidad
- ✅ **Domain Services** - Lógica que no pertenece a una entidad
- ✅ **Domain Events** - Eventos del dominio
- ✅ **Aggregates** - Clusters de entidades relacionadas

### 🔌 Application Layer (Ports)

- ✅ **Use Cases** - Casos de uso del sistema
- ✅ **Input Ports** - Interfaces para entradas
- ✅ **Output Ports** - Interfaces para salidas
- ✅ **DTOs** - Objetos de transferencia de datos

### 🔧 Infrastructure Layer (Adapters)

- ✅ **API REST** - FastAPI con OpenAPI/Swagger
- ✅ **CLI** - Interfaz de línea de comandos con Click
- ✅ **Persistence** - SQLAlchemy + PostgreSQL
- ✅ **Cache** - Redis
- ✅ **Message Queue** - Celery + RabbitMQ
- ✅ **Logging** - Structured logging
- ✅ **Monitoring** - Prometheus metrics

---

## 🛠️ Stack Tecnológico

| Capa | Tecnología | Propósito |
|------|-----------|-----------|
| **API** | FastAPI 0.104+ | Framework web async |
| **CLI** | Click 8.1+ | Command-line interface |
| **ORM** | SQLAlchemy 2.0+ | Database abstraction |
| **Cache** | Redis 5.0+ | Caching layer |
| **Queue** | Celery + RabbitMQ | Async task processing |
| **Validation** | Pydantic 2.0+ | Data validation |
| **Testing** | Pytest + Faker | Testing framework |
| **Container** | Docker + Compose | Containerization |

---

## 💻 Instalación & Uso

### Con Docker (Recomendado)

```bash
# Clonar repo
git clone https://github.com/Devdprivity/python-data-processing-service.git
cd python-data-processing-service

# Iniciar servicios
docker-compose up --build

# API disponible en: http://localhost:8000/docs
```

### Local

```bash
# Crear virtual environment
python -m venv venv
source venv/bin/activate  # o venv\Scripts\activate en Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar .env
cp .env.example .env

# Ejecutar API
uvicorn src.infrastructure.api.main:app --reload

# O usar CLI
python -m src.infrastructure.cli.commands --help
```

---

## 📊 Ejemplos de Uso

### 1. API REST

```bash
# Crear un job de procesamiento
curl -X POST "http://localhost:8000/api/v1/jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "data": {"records": [1, 2, 3]},
    "processing_type": "batch"
  }'

# Obtener estado de job
curl "http://localhost:8000/api/v1/jobs/{job_id}/status"

# Cancelar job
curl -X DELETE "http://localhost:8000/api/v1/jobs/{job_id}"
```

### 2. CLI

```bash
# Procesar datos
python -m src.infrastructure.cli.commands process --file data.json

# Ver estado de job
python -m src.infrastructure.cli.commands status --job-id abc-123

# Listar jobs
python -m src.infrastructure.cli.commands list --status pending
```

### 3. Python SDK

```python
from src.application.use_cases.process_data import ProcessDataUseCase
from src.infrastructure.persistence.repositories.job_repository import JobRepository

# Setup
repository = JobRepository(db_session)
use_case = ProcessDataUseCase(repository)

# Ejecutar
job_id = use_case.execute(data={"records": [1, 2, 3]})
print(f"Job created: {job_id}")
```

---

## 🧪 Testing

```bash
# Tests unitarios (domain + application)
pytest tests/unit/ -v

# Tests de integración
pytest tests/integration/ -v

# Tests E2E
pytest tests/e2e/ -v

# Coverage
pytest --cov=src --cov-report=html
```

### Ejemplo de Test

```python
# tests/unit/domain/test_data_processor.py
def test_data_processor_validates_input():
    processor = DataProcessor()

    with pytest.raises(InvalidDataException):
        processor.process(data=None)

# tests/integration/test_job_repository.py
def test_job_repository_saves_and_retrieves(db_session):
    repository = JobRepository(db_session)

    job = ProcessingJob(data={"test": True})
    repository.save(job)

    retrieved = repository.get_by_id(job.id)
    assert retrieved.id == job.id
```

---

## 🏆 Beneficios de esta Arquitectura

### Para el Negocio

- ⚡ **Time to Market** - Nuevas features más rápido
- 💰 **Reducción de Costos** - Menos bugs, menos mantenimiento
- 📈 **Escalabilidad** - Crece con el negocio
- 🔄 **Flexibilidad** - Cambios de tecnología sin reescribir todo

### Para Desarrolladores

- 🧪 **Testeable** - Tests rápidos y confiables
- 📚 **Mantenible** - Código fácil de entender
- 🔧 **Extensible** - Agregar features sin romper lo existente
- 🎯 **Enfocado** - Cada capa tiene un propósito claro

---

## 📚 Conceptos Avanzados Demostrados

### 1. Dependency Injection

```python
# Container de dependencias
class Container:
    def __init__(self):
        # Infrastructure
        self.db = Database(settings.DATABASE_URL)
        self.cache = RedisCache(settings.REDIS_URL)

        # Repositories
        self.job_repository = JobRepository(self.db)

        # Use Cases
        self.process_data = ProcessDataUseCase(
            job_repository=self.job_repository,
            cache=self.cache
        )
```

### 2. Repository Pattern

```python
# Port (Interface)
class JobRepositoryPort(ABC):
    @abstractmethod
    def save(self, job: ProcessingJob) -> None:
        pass

    @abstractmethod
    def get_by_id(self, job_id: JobId) -> Optional[ProcessingJob]:
        pass

# Adapter (Implementation)
class JobRepository(JobRepositoryPort):
    def save(self, job: ProcessingJob) -> None:
        model = JobModel.from_entity(job)
        self.db.add(model)
        self.db.commit()
```

### 3. Value Objects

```python
@dataclass(frozen=True)
class JobId:
    """Value Object para ID de Job"""
    value: str

    def __post_init__(self):
        if not self.value:
            raise ValueError("JobId cannot be empty")

    def __str__(self):
        return self.value
```

### 4. Domain Events

```python
@dataclass
class JobCompletedEvent:
    job_id: JobId
    completed_at: datetime
    result: Dict[str, Any]

# Publisher
class EventBus:
    def publish(self, event: JobCompletedEvent):
        # Notify all subscribers
        pass
```

---

## 🎓 Recursos de Aprendizaje

- [Clean Architecture - Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Hexagonal Architecture - Alistair Cockburn](https://alistair.cockburn.us/hexagonal-architecture/)
- [Domain-Driven Design - Eric Evans](https://www.domainlanguage.com/ddd/)
- [SOLID Principles](https://en.wikipedia.org/wiki/SOLID)

---

## 👨‍💻 Autor

**David Badell** - Arquitecto de Software Senior
- GitHub: [@Devdprivity](https://github.com/Devdprivity)
- Email: davidbadell42@gmail.com

Este proyecto demuestra experiencia en:
- ✅ Arquitectura de Software Empresarial
- ✅ Clean Code & SOLID Principles
- ✅ Domain-Driven Design (DDD)
- ✅ Hexagonal/Clean Architecture
- ✅ Testing & TDD

---

<div align="center">

**⭐ Si este proyecto te ayudó a entender Clean Architecture, dale una estrella ⭐**

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python)
![Clean Architecture](https://img.shields.io/badge/Clean-Architecture-green?style=for-the-badge)
![Best Practices](https://img.shields.io/badge/Best-Practices-orange?style=for-the-badge)

</div>
