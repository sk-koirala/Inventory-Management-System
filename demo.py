# demo.py — automated demonstration script
from inventory.persistence import load_system, save_system
from inventory.core import InventorySystem

# load seeded data
sys = load_system('sample_data/warehouse_data.json')

print("=== Inventory Snapshot ===")
for row in sys.inventory_matrix():
    print(row)

print("\n=== Place Order KIT_A x1 ===")
oid = sys.place_order('KIT_A', 1)
print("Order ID:", oid)

print("\n=== Process Next Order ===")
res = sys.process_next_order()
print("Processed:", res)

print("\n=== Truck Stack ===")
print(sys.truck_stack)

print("\n=== Ledger (last entries) ===")
entries = list(sys.ledger)
for e in entries[-10:]:
    print(f"{e.timestamp:.0f} | {e.action} | {e.sku} | {e.qty} | {e.note}")

# Save updated state (so you can inspect it in the CLI)
save_system(sys, 'sample_data/warehouse_data.json')
print("\nSaved state to sample_data/warehouse_data.json")
