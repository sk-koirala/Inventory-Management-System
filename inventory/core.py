from typing import Any, Dict, List, Optional, Tuple, Iterable, Set
from .models import Order
from .ledger import Ledger
import heapq, time

def now_ts() -> float:
    return time.time()

class InventorySystem:
    def __init__(self):
        self.inventory: List[List[Any]] = []
        self._sku_index: Dict[str,int] = {}
        self.ledger = Ledger()
        self.orders_queue: List[Order] = []
        self.backorders_heap: List[Tuple[float,int,Order]] = []
        self._bo_counter = 0
        self.truck_stack: List[Tuple[int,str,int]] = []
        self._next_order_id = 1

    def _reindex(self):
        self._sku_index.clear()
        for i,row in enumerate(self.inventory):
            self._sku_index[row[0]] = i

    def has_sku(self, sku: str) -> bool:
        return sku in self._sku_index

    def get_row(self, sku: str) -> Optional[List[Any]]:
        idx = self._sku_index.get(sku)
        return self.inventory[idx] if idx is not None else None

    def add_product(self, sku: str, name: str, category: str, unit_cost: float, stock: int = 0, is_composite: bool=False, components: Optional[List[Tuple[str,int]]]=None) -> None:
        if self.has_sku(sku):
            raise ValueError(f"SKU '{sku}' already exists")
        comps: List[Tuple[str,int]] = []
        if is_composite:
            if not components:
                raise ValueError("Composite product requires components")
            for c,q in components:
                if q <= 0:
                    raise ValueError("Component quantities must be positive")
                comps.append((c,int(q)))
        row = [sku, name, category, float(unit_cost), int(stock), bool(is_composite), comps]
        self.inventory.append(row)
        self._sku_index[sku] = len(self.inventory)-1
        self.ledger.append("ADD_PRODUCT", sku, stock, f"Added {name} (composite={is_composite})")

    def update_stock(self, sku: str, delta: int, note: str = "") -> None:
        row = self.get_row(sku)
        if not row: raise ValueError("Unknown SKU")
        new = row[4] + int(delta)
        if new < 0: raise ValueError("Stock cannot go negative")
        row[4] = new
        self.ledger.append("STOCK_CHANGE", sku, int(delta), note or "Manual stock update")

    def cost_of(self, sku: str) -> float:
        visited: Set[str] = set()
        return self._cost_rec(sku, visited)

    def _cost_rec(self, sku: str, visited: Set[str]) -> float:
        if sku in visited:
            raise ValueError(f"Cycle detected in BOM at {sku}")
        visited.add(sku)
        row = self.get_row(sku)
        if not row: raise ValueError("Unknown SKU")
        if not row[5]:
            return float(row[3])
        total = 0.0
        for child, q in row[6]:
            total += self._cost_rec(child, visited) * q
        return total

    def _plan_reservation(self, sku: str, qty: int, visited: Set[str], plan: List[Tuple[str,int]]) -> bool:
        if sku in visited: return False
        visited.add(sku)
        row = self.get_row(sku)
        if not row: return False
        if not row[5]:
            if row[4] >= qty:
                plan.append((sku,qty))
                return True
            return False
        for child, cq in row[6]:
            need = cq * qty
            if not self._plan_reservation(child, need, visited, plan):
                return False
        return True

    def reserve(self, sku: str, qty: int) -> bool:
        plan: List[Tuple[str,int]] = []
        if not self._plan_reservation(sku, qty, set(), plan):
            return False
        for s,q in plan:
            self.update_stock(s, -q, note=f"Reserved for order {sku} x{qty}")
        return True

    def place_order(self, sku: str, qty: int) -> int:
        if qty <= 0: raise ValueError("Qty must be positive")
        if not self.has_sku(sku): raise ValueError("Unknown SKU")
        oid = self._next_order_id; self._next_order_id += 1
        o = Order(oid, sku, qty, now_ts())
        self.orders_queue.append(o)
        self.ledger.append("ORDER_PLACED", sku, qty, f"Order#{oid} placed")
        return oid

    def process_next_order(self):
        if not self.orders_queue:
            return None
        order = self.orders_queue.pop(0)
        if self.reserve(order.sku, order.qty):
            self.truck_stack.append((order.order_id, order.sku, order.qty))
            self.ledger.append("ORDER_FULFILLED", order.sku, order.qty, f"Order#{order.order_id} fulfilled")
            return True
        else:
            heapq.heappush(self.backorders_heap, (order.created_at, self._bo_counter, order)); self._bo_counter += 1
            self.ledger.append("BACKORDERED", order.sku, order.qty, f"Order#{order.order_id} backordered")
            return False

    def try_fulfill_backorders(self) -> int:
        kept = []
        filled = 0
        while self.backorders_heap:
            created, cnt, order = heapq.heappop(self.backorders_heap)
            if self.reserve(order.sku, order.qty):
                self.truck_stack.append((order.order_id, order.sku, order.qty))
                self.ledger.append("BACKORDER_FILLED", order.sku, order.qty, f"Order#{order.order_id} filled")
                filled += 1
            else:
                kept.append((created,cnt,order))
        for it in kept: heapq.heappush(self.backorders_heap, it)
        return filled

    def truck_unload(self):
        if not self.truck_stack: return None
        oid, sku, qty = self.truck_stack.pop()
        self.ledger.append("TRUCK_UNLOAD", sku, qty, f"Order#{oid} unloaded")
        return (oid,sku,qty)

    def inventory_matrix(self):
        out = []
        for r in self.inventory:
            comps = ", ".join(f"{c}:{q}" for c,q in r[6]) if r[5] else "-"
            out.append([r[0], r[1], r[2], f"{r[3]:.2f}", r[4], "Yes" if r[5] else "No", comps])
        return out

    def low_stock_matrix(self, threshold:int=5):
        return [[r[0], r[1], r[2], r[4]] for r in self.inventory if r[4] <= threshold and not r[5]]

    def to_dict(self):
        return {
            "inventory": self.inventory,
            "ledger": self.ledger.to_list(),
            "orders_queue": [o.__dict__ for o in self.orders_queue],
            "backorders_heap": [ (t[0], t[1], t[2].__dict__) for t in self.backorders_heap],
            "truck_stack": self.truck_stack,
            "next_order_id": self._next_order_id,
            "bo_counter": self._bo_counter,
        }

    @staticmethod
    def from_dict(data: dict) -> 'InventorySystem':
        sys = InventorySystem()
        sys.inventory = data.get("inventory", [])
        sys._reindex()
        sys.ledger = Ledger.from_list(data.get("ledger", []))
        sys.orders_queue = [ Order(**o) for o in data.get("orders_queue", []) ]
        sys.backorders_heap = []
        for t in data.get("backorders_heap", []):
            order = Order(**t[2])
            heapq.heappush(sys.backorders_heap, (t[0], t[1], order))
        sys.truck_stack = [tuple(x) for x in data.get("truck_stack", [])]
        sys._next_order_id = data.get("next_order_id", 1)
        sys._bo_counter = data.get("bo_counter", 0)
        return sys
