from .core import InventorySystem
from .persistence import save_system, load_system
from pathlib import Path
from datetime import datetime

DATA_PATH = Path('sample_data/warehouse_data.json')

def print_rule(char='-', width=80):
    print(char*width)

def print_table(matrix, headers):
    rows = [[str(cell) for cell in row] for row in matrix]
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))
    def fmt(row):
        return ' | '.join(cell.ljust(widths[i]) for i,cell in enumerate(row))
    print_rule('=')
    print(fmt(headers))
    print_rule('-')
    for r in rows:
        print(fmt(r))
    print_rule('=')

def seed_sample_data(sys: InventorySystem):
    if sys.inventory:
        return
    sys.add_product('W1','Widget-Red','Widget',3.50,stock=50)
    sys.add_product('W2','Widget-Blue','Widget',4.00,stock=40)
    sys.add_product('B1','Bolt-M4','Hardware',0.10,stock=500)
    sys.add_product('N1','Nut-M4','Hardware',0.08,stock=500)
    sys.add_product('P1','Plate-10cm','MetalPart',1.20,stock=120)
    sys.add_product('KIT_A','Starter-Kit-A','Kit',0.0,stock=0,is_composite=True,components=[('B1',2),('N1',2),('P1',1),('W1',1)])

def menu():
    print_rule('=')
    print('Inventory DSA CLI — Menu')
    print_rule('=')
    print('1) Add base product')
    print('2) Add composite product')
    print('3) Update stock')
    print('4) Place order')
    print('5) Process next order')
    print('6) Process all orders')
    print('7) Try fulfill backorders')
    print('8) Unload truck (LIFO)')
    print('9) Inventory report')
    print('10) Low stock report')
    print('11) Cost of product')
    print('12) View ledger')
    print('13) Save state')
    print('14) Exit')
    print_rule('=')

def time_fmt(ts):
    return datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')

def main():
    sys = load_system(str(DATA_PATH))
    if not sys.inventory:
        seed_sample_data(sys)
        save_system(sys, str(DATA_PATH))
        print('Sample data seeded to sample_data/warehouse_data.json')
    while True:
        try:
            menu()
            c = input('Choice: ').strip()
            if c=='1':
                sku = input('SKU: ').strip(); name = input('Name: ').strip(); cat = input('Category: ').strip(); cost = float(input('Unit cost: ')); stock = int(input('Initial stock: '))
                sys.add_product(sku,name,cat,cost,stock)
                print('Added')
            elif c=='2':
                sku=input('Composite SKU: ').strip(); name=input('Name: ').strip(); cat=input('Category: ').strip(); stock=int(input('Initial assembled stock: '))
                comps=[]
                print('Add components (blank to stop)')
                while True:
                    cs = input('  Component SKU (blank to stop): ').strip()
                    if not cs: break
                    if not sys.has_sku(cs): print('Unknown SKU'); continue
                    q=int(input('  Qty: '))
                    comps.append((cs,q))
                if not comps: print('No components provided'); continue
                sys.add_product(sku,name,cat,0.0,stock,is_composite=True,components=comps)
                print('Composite added')
            elif c=='3':
                sku=input('SKU: ').strip()
                if not sys.has_sku(sku): print('Unknown'); continue
                delta=int(input('Delta (use negative to reduce): '))
                sys.update_stock(sku, delta)
                if delta>0:
                    f = sys.try_fulfill_backorders();
                    if f>0: print(f'Auto-filled {f} backorders')
                print('Updated')
            elif c=='4':
                sku=input('Order SKU: ').strip()
                if not sys.has_sku(sku): print('Unknown SKU'); continue
                qty=int(input('Qty: ')); oid = sys.place_order(sku,qty); print(f'Placed Order#{oid}')
            elif c=='5':
                res = sys.process_next_order();
                print('Processed next order:', res)
            elif c=='6':
                while sys.orders_queue:
                    sys.process_next_order(); print('Processed one')
            elif c=='7':
                f = sys.try_fulfill_backorders(); print(f'Fulfilled {f}')
            elif c=='8':
                u = sys.truck_unload(); print('Unloaded:', u)
            elif c=='9':
                matrix = sys.inventory_matrix();
                if not matrix: print('Empty');
                else: print_table(matrix, ['SKU','Name','Category','UnitCost','Stock','Composite','Components'])
            elif c=='10':
                t = int(input('Threshold (0 for 5): '));
                if t==0: t=5
                m = sys.low_stock_matrix(t)
                if not m: print('No low stock')
                else: print_table(m, ['SKU','Name','Category','Stock'])
            elif c=='11':
                sku=input('SKU: ').strip(); print('Cost =', sys.cost_of(sku))
            elif c=='12':
                entries = list(sys.ledger)
                if not entries: print('Ledger empty')
                else:
                    tail = entries[-20:]
                    print_table([[time_fmt(n.timestamp), n.action, n.sku, n.qty, n.note] for n in tail], ['Time','Action','SKU','Qty','Note'])
            elif c=='13':
                save_system(sys, str(DATA_PATH)); print('Saved')
            elif c=='14':
                save_system(sys, str(DATA_PATH)); print('Bye'); break
            else:
                print('Unknown')
        except KeyboardInterrupt:
            print('\\nInterrupted — saving and exiting'); save_system(sys,str(DATA_PATH)); break
        except Exception as e:
            print('Error:', e)
