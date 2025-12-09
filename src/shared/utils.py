"""
Shared Utilities

Funciones de utilidad compartidas.
"""

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID, uuid4


def generate_id() -> str:
    """
    Genera un identificador único.
    
    Returns:
        String con UUID v4
    """
    return str(uuid4())


def format_datetime(
    dt: Optional[datetime] = None,
    format_str: str = "%Y-%m-%dT%H:%M:%S.%fZ",
) -> str:
    """
    Formatea una fecha/hora a string ISO.
    
    Args:
        dt: Fecha a formatear (usa ahora si es None)
        format_str: Formato de salida
        
    Returns:
        String con la fecha formateada
    """
    if dt is None:
        dt = datetime.now(timezone.utc)
    return dt.strftime(format_str)


def parse_datetime(
    date_string: str,
    format_str: str = "%Y-%m-%dT%H:%M:%S.%fZ",
) -> datetime:
    """
    Parsea un string a datetime.
    
    Args:
        date_string: String con la fecha
        format_str: Formato del string
        
    Returns:
        Objeto datetime
    """
    return datetime.strptime(date_string, format_str)


def is_valid_uuid(value: str) -> bool:
    """
    Verifica si un string es un UUID válido.
    
    Args:
        value: String a verificar
        
    Returns:
        True si es un UUID válido
    """
    try:
        UUID(value)
        return True
    except (ValueError, AttributeError):
        return False


def truncate_string(
    value: str,
    max_length: int = 100,
    suffix: str = "...",
) -> str:
    """
    Trunca un string si excede el límite.
    
    Args:
        value: String a truncar
        max_length: Longitud máxima
        suffix: Sufijo para strings truncados
        
    Returns:
        String truncado o original
    """
    if len(value) <= max_length:
        return value
    return value[:max_length - len(suffix)] + suffix


def safe_get(
    data: dict[str, Any],
    *keys: str,
    default: Any = None,
) -> Any:
    """
    Obtiene un valor anidado de un diccionario de forma segura.
    
    Args:
        data: Diccionario fuente
        *keys: Claves anidadas
        default: Valor por defecto si no existe
        
    Returns:
        Valor encontrado o default
        
    Example:
        value = safe_get(data, "user", "profile", "email")
    """
    result = data
    for key in keys:
        if isinstance(result, dict):
            result = result.get(key)
        else:
            return default
        if result is None:
            return default
    return result


def chunk_list(lst: list[Any], chunk_size: int) -> list[list[Any]]:
    """
    Divide una lista en chunks de tamaño específico.
    
    Args:
        lst: Lista a dividir
        chunk_size: Tamaño de cada chunk
        
    Returns:
        Lista de chunks
        
    Example:
        chunks = chunk_list([1, 2, 3, 4, 5], 2)
        # [[1, 2], [3, 4], [5]]
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def merge_dicts(*dicts: dict[str, Any]) -> dict[str, Any]:
    """
    Combina múltiples diccionarios.
    
    Args:
        *dicts: Diccionarios a combinar
        
    Returns:
        Diccionario combinado (los últimos sobrescriben)
    """
    result: dict[str, Any] = {}
    for d in dicts:
        if d:
            result.update(d)
    return result


def calculate_percentage(part: float, total: float, decimals: int = 2) -> float:
    """
    Calcula un porcentaje de forma segura.
    
    Args:
        part: Parte del total
        total: Total
        decimals: Decimales a redondear
        
    Returns:
        Porcentaje calculado (0 si total es 0)
    """
    if total == 0:
        return 0.0
    return round((part / total) * 100, decimals)
