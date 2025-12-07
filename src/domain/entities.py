from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Product:
    """Product Entity - Domain Model"""
    id: Optional[int]
    name: str
    price: float
    stock: int
    created_at: datetime
    
    def is_available(self) -> bool:
        return self.stock > 0
    
    def reduce_stock(self, quantity: int) -> None:
        if quantity > self.stock:
            raise ValueError("Insufficient stock")
        self.stock -= quantity

@dataclass
class Order:
    """Order Entity - Aggregate Root"""
    id: Optional[int]
    product_id: int
    quantity: int
    total_price: float
    status: str
    created_at: datetime
    
    def calculate_total(self, product_price: float) -> float:
        return product_price * self.quantity
    
    def complete(self) -> None:
        if self.status != "pending":
            raise ValueError("Order already processed")
        self.status = "completed"
