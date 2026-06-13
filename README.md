# BitePlate Smart Restaurant Management System (SRMS)

A Python prototype of a restaurant management system demonstrating Object-Oriented Programming principles and Design Patterns.

## Language & IDE Justification

Python was chosen for this project due to its clean syntax that maps naturally to OOP concepts (classes, interfaces via ABC, inheritance), its rich standard library, and its dynamic typing which accelerates prototyping. Python's `abc` module provides clean abstract base classes, and its first-class functions pair well with behavioural patterns like Strategy and Command. The IDE used is Visual Studio Code with Python extensions for linting, type checking, and debugging — chosen for its lightweight profile and excellent PlantUML integration.

## Setup & Run Instructions

### Prerequisites
- Python 3.10+
- Flask and python-dateutil

```bash
pip install -r requirements.txt
```

### Running the Application (Console)

```bash
cd src
python3 main.py
```

### Running the Application (Web UI)

```bash
cd src
python3 web_app.py
# Open http://localhost:8080 in your browser
```

### Features
1. **Login System** — Choose role: Waiter, Chef, Cashier, or Manager
2. **Menu Browser** — View all menu items with allergens and combo deals
3. **Table Management** — Track table lifecycle (Free → Reserved → Occupied → Awaiting Bill → Cleared)
4. **Order Taking** — Select items from menu, add quantities, confirm orders
5. **Kitchen Queue** — Command-based queue with execute/undo (Command Pattern)
6. **Pricing Engine** — Swappable pricing strategies (Strategy Pattern)
7. **Billing** — Itemised bills with tax, tips, and bill splitting
8. **Order History** — Singleton-based log with analytics queries
9. **Allergy Alerts** — Observer-based notification system
10. **Legacy Display Adapter** — Adapt modern orders for legacy kitchen screens
11. **Build Your Own Burger** — Decorator pattern for menu customisation
12. **Reservations** — Book tables in advance
13. **Analytics Dashboard** — Revenue, top items, average spend
14. **Staff Permissions** — Role-based access control

### Screenshots
Screenshots of the application in action are available in the `screenshots/` directory.

### Project Structure

```
src/
├── main.py                    # Console application entry point
├── web_app.py                 # Flask web application (port 8080)
├── templates/                 # Jinja2 HTML templates (Tailwind CSS + Alpine.js)
│   ├── base.html              # Layout with navigation
│   ├── login.html             # Role selection cards
│   ├── dashboard.html         # Table status overview
│   ├── menu.html              # Menu grid with category filter
│   ├── order.html             # Order taking interface
│   ├── kitchen.html           # Kitchen queue with undo
│   ├── billing.html           # Itemised bill with tip/split
│   ├── analytics.html         # Chart.js analytics dashboard
│   └── reservations.html      # Booking form and list
├── models/
│   ├── menu_item.py           # MenuItem hierarchy (abstract + subclasses)
│   ├── combo_meal.py          # ComboMeal with discount
│   ├── order.py               # Order + OrderItem
│   ├── table.py               # Table with status lifecycle
│   ├── staff.py               # Staff hierarchy (Waiter, Chef, Cashier, Manager)
│   ├── bill.py                # Bill + BillLineItem (tax, tips, split)
│   └── reservation.py         # Reservation model
├── patterns/
│   ├── command.py             # Command: KitchenQueue, PrepareOrder, CancelOrder
│   ├── singleton.py           # Singleton: OrderHistoryLog + OrderRecord
│   ├── strategy.py            # Strategy: Pricing (Standard, HappyHour, Loyalty)
│   ├── observer.py            # Observer: Allergy alert system
│   ├── adapter.py             # Adapter: Legacy kitchen display
│   └── decorator.py           # Decorator: Build Your Own Burger
└── services/
    ├── staff_permissions.py   # Role-based access control
    └── data_preloader.py      # Sample menu, tables, staff data
```
