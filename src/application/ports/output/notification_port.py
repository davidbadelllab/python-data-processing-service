"""
Notification Port

Puerto de salida para envío de notificaciones y eventos.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class NotificationPort(ABC):
    """
    Puerto de notificaciones para comunicación de eventos.
    
    Define las operaciones para notificar eventos del sistema
    a otros componentes o sistemas externos.
    """
    
    @abstractmethod
    async def notify(
        self,
        event_type: str,
        payload: Dict[str, Any],
        recipients: Optional[List[str]] = None,
    ) -> bool:
        """
        Envía una notificación.
        
        Args:
            event_type: Tipo de evento (ej: "job_created", "job_completed")
            payload: Datos del evento
            recipients: Lista de destinatarios (opcional)
            
        Returns:
            True si la notificación se envió correctamente
        """
        pass
    
    @abstractmethod
    async def notify_batch(
        self,
        notifications: List[Dict[str, Any]],
    ) -> Dict[str, bool]:
        """
        Envía múltiples notificaciones en lote.
        
        Args:
            notifications: Lista de notificaciones, cada una con
                          event_type, payload y recipients opcionales
            
        Returns:
            Diccionario con el resultado de cada notificación
        """
        pass
    
    @abstractmethod
    async def subscribe(
        self,
        event_types: List[str],
        callback_url: str,
    ) -> str:
        """
        Suscribe un endpoint a ciertos tipos de eventos.
        
        Args:
            event_types: Tipos de eventos a los que suscribirse
            callback_url: URL a la que enviar las notificaciones
            
        Returns:
            ID de la suscripción
        """
        pass
    
    @abstractmethod
    async def unsubscribe(self, subscription_id: str) -> bool:
        """
        Cancela una suscripción.
        
        Args:
            subscription_id: ID de la suscripción a cancelar
            
        Returns:
            True si se canceló correctamente
        """
        pass
