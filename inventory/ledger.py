from typing import Optional, Iterable, List, Dict, Any
import time

def now_ts() -> float:
    return time.time()

class LedgerNode:
    __slots__ = ("timestamp", "action", "sku", "qty", "note", "next")
    def __init__(self, timestamp: float, action: str, sku: str, qty: int, note: str):
        self.timestamp = timestamp
        self.action = action
        self.sku = sku
        self.qty = qty
        self.note = note
        self.next: Optional[LedgerNode] = None

class Ledger:
    def __init__(self):
        self.head: Optional[LedgerNode] = None
        self.tail: Optional[LedgerNode] = None
        self.count = 0

    def append(self, action: str, sku: str, qty: int, note: str) -> None:
        node = LedgerNode(now_ts(), action, sku, qty, note)
        if not self.head:
            self.head = self.tail = node
        else:
            assert self.tail is not None
            self.tail.next = node
            self.tail = node
        self.count += 1

    def __iter__(self) -> Iterable[LedgerNode]:
        cur = self.head
        while cur:
            yield cur
            cur = cur.next

    def to_list(self) -> List[Dict[str, Any]]:
        return [{"timestamp": n.timestamp, "action": n.action, "sku": n.sku, "qty": n.qty, "note": n.note} for n in self]

    @staticmethod
    def from_list(items: List[Dict[str, Any]]) -> "Ledger":
        led = Ledger()
        for it in items:
            node = LedgerNode(it["timestamp"], it["action"], it["sku"], it["qty"], it["note"])
            if not led.head:
                led.head = led.tail = node
            else:
                assert led.tail is not None
                led.tail.next = node
                led.tail = node
            led.count += 1
        return led
