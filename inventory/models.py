from dataclasses import dataclass

@dataclass
class Order:
    order_id: int
    sku: str
    qty: int
    created_at: float
