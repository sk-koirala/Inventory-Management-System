# Inventory Management System using Python and DSA

## Project Overview
The Inventory Management System is a **command-line Python application** designed to manage products, stock levels, orders, and warehouse operations efficiently.  
It demonstrates the practical application of **Data Structures and Algorithms (DSA)**, including lists, matrices, recursion, functions, loops, linked lists, stacks, queues, and priority queues.

The system simulates real-world warehouse operations such as inventory tracking, order processing, backorder handling, truck loading/unloading, and ledger-based transaction auditing.  

---

## Key Features
- **Inventory Management:** Add, update, and view products.  
- **Inventory Reports:** Generate detailed reports using lists and matrices.  
- **Composite Product Cost Calculation:** Compute costs recursively for multi-part products.  
- **Order Management:** Place, view, and process orders using FIFO queues.  
- **Backorder Handling:** Manage out-of-stock orders with priority queues.  
- **Truck Simulation:** Load/unload items using LIFO stacks.  
- **Transaction Ledger:** Maintain a complete audit trail using linked lists.  
- **Persistence:** Save and load inventory, orders, and ledger via JSON files.  
- **Menu-driven CLI:** User-friendly command-line interface.  
- **Demo Script:** Automatic demonstration of all system functionalities.

---

## DSA Concepts Applied
| Concept          | Usage in Project                                    |
|-----------------|----------------------------------------------------|
| Lists            | Store inventory, orders, and stock details        |
| Matrices         | Generate inventory reports                         |
| Recursion        | Calculate composite product costs                  |
| Functions & Loops| Modular CLI operations                             |
| Linked Lists     | Maintain ledger of all transactions               |
| Queue (FIFO)     | Process customer orders                            |
| Priority Queue   | Manage backorders based on priority               |
| Stack (LIFO)     | Simulate truck loading/unloading                   |

---


Usage Instructions

Launch the app: python main.py

Select any of the 14 menu options to perform tasks:

View inventory

Add/update products

Place/fulfill orders

Manage backorders

Load/unload trucks

View ledger

Compute composite product cost

Follow prompts for SKU, quantity, or product selection.

Data is automatically saved in sample_data/warehouse_data.json.

## Installation

Ensure Python 3.8+ is installed

python --version


Install dependencies (if any)

pip install -r requirements.txt


Run the application

python main.py


Optional: Run demo script

python demo.py