from abc import ABC, abstractmethod
from typing import List, Optional
from .entities import Product, Order

class ProductRepository(ABC):
    """Port - Product Repository Interface"""
    
    @abstractmethod
    def save(self, product: Product) -> Product:
        pass
    
    @abstractmethod
    def find_by_id(self, product_id: int) -> Optional[Product]:
        pass
    
    @abstractmethod
    def find_all(self) -> List[Product]:
        pass

class OrderRepository(ABC):
    """Port - Order Repository Interface"""
    
    @abstractmethod
    def save(self, order: Order) -> Order:
        pass
    
    @abstractmethod
    def find_by_id(self, order_id: int) -> Optional[Order]:
        pass
