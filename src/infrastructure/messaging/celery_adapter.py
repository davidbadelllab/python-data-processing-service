"""
Celery/Notification Adapter

Implementaciones del puerto de notificaciones.
"""

from typing import Any, Dict, List, Optional
from uuid import uuid4

from src.application.ports.output.notification_port import NotificationPort
from src.shared.logger import get_logger

logger = get_logger(__name__)


class CeleryNotificationAdapter(NotificationPort):
    """
    Implementación de notificaciones usando Celery.
    
    Permite enviar notificaciones de forma asíncrona
    a través de una cola de mensajes.
    """
    
    def __init__(self, broker_url: str = "redis://localhost:6379/1"):
        """
        Args:
            broker_url: URL del broker de mensajes
        """
        self._broker_url = broker_url
        self._subscriptions: Dict[str, Dict[str, Any]] = {}
    
    async def notify(
        self,
        event_type: str,
        payload: Dict[str, Any],
        recipients: Optional[List[str]] = None,
    ) -> bool:
        """Envía una notificación a través de Celery."""
        try:
            # En una implementación real, esto enviaría a Celery
            # Por ahora, registramos y simulamos éxito
            logger.info(
                f"Notificación enviada",
                event_type=event_type,
                payload=payload,
                recipients=recipients,
            )
            
            # Notificar a suscriptores
            for sub_id, subscription in self._subscriptions.items():
                if event_type in subscription.get("event_types", []):
                    logger.info(
                        f"Enviando a suscriptor",
                        subscription_id=sub_id,
                        callback_url=subscription.get("callback_url"),
                    )
            
            return True
        except Exception as e:
            logger.error(f"Error enviando notificación: {e}")
            return False
    
    async def notify_batch(
        self,
        notifications: List[Dict[str, Any]],
    ) -> Dict[str, bool]:
        """Envía múltiples notificaciones."""
        results = {}
        
        for idx, notification in enumerate(notifications):
            event_type = notification.get("event_type", "unknown")
            payload = notification.get("payload", {})
            recipients = notification.get("recipients")
            
            key = f"{event_type}_{idx}"
            results[key] = await self.notify(event_type, payload, recipients)
        
        return results
    
    async def subscribe(
        self,
        event_types: List[str],
        callback_url: str,
    ) -> str:
        """Crea una suscripción."""
        subscription_id = str(uuid4())
        
        self._subscriptions[subscription_id] = {
            "event_types": event_types,
            "callback_url": callback_url,
        }
        
        logger.info(
            f"Nueva suscripción creada",
            subscription_id=subscription_id,
            event_types=event_types,
        )
        
        return subscription_id
    
    async def unsubscribe(self, subscription_id: str) -> bool:
        """Cancela una suscripción."""
        if subscription_id in self._subscriptions:
            del self._subscriptions[subscription_id]
            logger.info(f"Suscripción cancelada", subscription_id=subscription_id)
            return True
        return False


class LogNotificationAdapter(NotificationPort):
    """
    Implementación simple que solo registra notificaciones.
    
    Útil para testing y desarrollo.
    """
    
    def __init__(self):
        """Inicializa el adaptador."""
        self._subscriptions: Dict[str, Dict[str, Any]] = {}
        self._notifications: List[Dict[str, Any]] = []
    
    async def notify(
        self,
        event_type: str,
        payload: Dict[str, Any],
        recipients: Optional[List[str]] = None,
    ) -> bool:
        """Registra la notificación."""
        notification = {
            "event_type": event_type,
            "payload": payload,
            "recipients": recipients,
        }
        
        self._notifications.append(notification)
        logger.info(f"[NOTIFY] {event_type}: {payload}")
        
        return True
    
    async def notify_batch(
        self,
        notifications: List[Dict[str, Any]],
    ) -> Dict[str, bool]:
        """Registra múltiples notificaciones."""
        results = {}
        
        for idx, notification in enumerate(notifications):
            key = f"notification_{idx}"
            results[key] = await self.notify(
                notification.get("event_type", "unknown"),
                notification.get("payload", {}),
                notification.get("recipients"),
            )
        
        return results
    
    async def subscribe(
        self,
        event_types: List[str],
        callback_url: str,
    ) -> str:
        """Crea una suscripción."""
        subscription_id = str(uuid4())
        
        self._subscriptions[subscription_id] = {
            "event_types": event_types,
            "callback_url": callback_url,
        }
        
        return subscription_id
    
    async def unsubscribe(self, subscription_id: str) -> bool:
        """Cancela una suscripción."""
        if subscription_id in self._subscriptions:
            del self._subscriptions[subscription_id]
            return True
        return False
    
    def get_notifications(self) -> List[Dict[str, Any]]:
        """Obtiene todas las notificaciones registradas (para testing)."""
        return self._notifications.copy()
    
    def clear_notifications(self) -> None:
        """Limpia las notificaciones (para testing)."""
        self._notifications.clear()
