"""
DataProcessor Domain Service

Servicio de dominio que contiene la lógica central de procesamiento de datos.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

from src.domain.entities.data_record import DataRecord


class ProcessingStrategy(ABC):
    """Estrategia base para procesamiento de datos."""
    
    @abstractmethod
    def process(self, record: DataRecord) -> Dict[str, Any]:
        """
        Procesa un registro individual.
        
        Args:
            record: Registro a procesar
            
        Returns:
            Resultado del procesamiento
        """
        pass


class TransformationStrategy(ProcessingStrategy):
    """Estrategia de transformación de datos."""
    
    def __init__(self, transformations: Dict[str, Callable[[Any], Any]]):
        """
        Args:
            transformations: Diccionario de campo -> función de transformación
        """
        self.transformations = transformations
    
    def process(self, record: DataRecord) -> Dict[str, Any]:
        """Aplica las transformaciones al registro."""
        result = dict(record.content)
        for field, transform in self.transformations.items():
            if field in result:
                result[field] = transform(result[field])
        return result


class ValidationStrategy(ProcessingStrategy):
    """Estrategia de validación de datos."""
    
    def __init__(self, validators: Dict[str, Callable[[Any], bool]]):
        """
        Args:
            validators: Diccionario de campo -> función de validación
        """
        self.validators = validators
    
    def process(self, record: DataRecord) -> Dict[str, Any]:
        """Valida el registro y retorna resultado de validación."""
        validation_results = {}
        for field, validator in self.validators.items():
            if field in record.content:
                validation_results[field] = {
                    "valid": validator(record.content[field]),
                    "value": record.content[field]
                }
            else:
                validation_results[field] = {
                    "valid": False,
                    "error": "Campo no encontrado"
                }
        return {
            "record_id": str(record.id),
            "validations": validation_results,
            "is_valid": all(v.get("valid", False) for v in validation_results.values())
        }


class AggregationStrategy(ProcessingStrategy):
    """Estrategia de agregación de datos."""
    
    def __init__(self, aggregation_fields: List[str]):
        """
        Args:
            aggregation_fields: Campos a incluir en la agregación
        """
        self.aggregation_fields = aggregation_fields
    
    def process(self, record: DataRecord) -> Dict[str, Any]:
        """Extrae campos para agregación."""
        return {
            field: record.content.get(field)
            for field in self.aggregation_fields
            if field in record.content
        }


@dataclass
class ProcessingResult:
    """Resultado del procesamiento de datos."""
    
    total_records: int
    processed_records: int
    failed_records: int
    results: List[Dict[str, Any]]
    errors: List[Dict[str, Any]]
    
    @property
    def success_rate(self) -> float:
        """Tasa de éxito del procesamiento."""
        if self.total_records == 0:
            return 0.0
        return (self.processed_records / self.total_records) * 100


class DataProcessorService:
    """
    Servicio de dominio para procesamiento de datos.
    
    Este servicio encapsula la lógica de procesamiento de datos,
    aplicando diferentes estrategias según la configuración.
    """
    
    def __init__(self, strategy: Optional[ProcessingStrategy] = None):
        """
        Args:
            strategy: Estrategia de procesamiento a utilizar
        """
        self._strategy = strategy
    
    def set_strategy(self, strategy: ProcessingStrategy) -> None:
        """
        Establece la estrategia de procesamiento.
        
        Args:
            strategy: Nueva estrategia a utilizar
        """
        self._strategy = strategy
    
    def process_records(
        self,
        records: List[DataRecord],
        on_progress: Optional[Callable[[int, int], None]] = None
    ) -> ProcessingResult:
        """
        Procesa una lista de registros.
        
        Args:
            records: Lista de registros a procesar
            on_progress: Callback opcional para reportar progreso (actual, total)
            
        Returns:
            Resultado del procesamiento
            
        Raises:
            ValueError: Si no se ha establecido una estrategia
        """
        if self._strategy is None:
            raise ValueError("No se ha establecido una estrategia de procesamiento")
        
        results: List[Dict[str, Any]] = []
        errors: List[Dict[str, Any]] = []
        total = len(records)
        
        for index, record in enumerate(records):
            try:
                result = self._strategy.process(record)
                result["_record_id"] = str(record.id)
                results.append(result)
            except Exception as e:
                errors.append({
                    "record_id": str(record.id),
                    "error": str(e),
                    "error_type": type(e).__name__
                })
            
            if on_progress:
                on_progress(index + 1, total)
        
        return ProcessingResult(
            total_records=total,
            processed_records=len(results),
            failed_records=len(errors),
            results=results,
            errors=errors
        )
    
    def process_single(self, record: DataRecord) -> Dict[str, Any]:
        """
        Procesa un único registro.
        
        Args:
            record: Registro a procesar
            
        Returns:
            Resultado del procesamiento
            
        Raises:
            ValueError: Si no se ha establecido una estrategia
        """
        if self._strategy is None:
            raise ValueError("No se ha establecido una estrategia de procesamiento")
        
        return self._strategy.process(record)
