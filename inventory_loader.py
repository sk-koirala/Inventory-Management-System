import sys
sys.path.insert(0, '/mnt/data/inventory_project')
from inventory.core import InventorySystem
from inventory.persistence import save_system
s = InventorySystem()
s.add_product('W1','Widget-Red','Widget',3.50,stock=50)
s.add_product('W2','Widget-Blue','Widget',4.00,stock=40)
s.add_product('B1','Bolt-M4','Hardware',0.10,stock=500)
s.add_product('N1','Nut-M4','Hardware',0.08,stock=500)
s.add_product('P1','Plate-10cm','MetalPart',1.20,stock=120)
s.add_product('KIT_A','Starter-Kit-A','Kit',0.0,stock=0,is_composite=True,components=[('B1',2),('N1',2),('P1',1),('W1',1)])
save_system(s, 'sample_data/warehouse_data.json')
print('Wrote sample_data/warehouse_data.json')
