from models.menu_item import Starter, MainCourse, Dessert, Beverage
from models.combo_meal import ComboMeal
from models.table import Table
from models.staff import Waiter, Chef, Cashier, Manager


def create_menu() -> list:
    menu = []

    starters = [
        Starter("Bruschetta", 8.99, "Toasted bread with tomato and basil"),
        Starter("Caesar Salad", 10.99, "Romaine lettuce with Caesar dressing"),
        Starter("Garlic Bread", 5.99, "Baked baguette with garlic butter"),
        Starter("Soup of the Day", 6.99, "Chef's daily soup selection"),
    ]
    starters[2].add_allergen("Gluten")
    menu.extend(starters)

    mains = [
        MainCourse("Grilled Salmon", 18.99, "Atlantic salmon with lemon butter"),
        MainCourse("Beef Burger", 14.99, "Angus beef patty with fries"),
        MainCourse("Chicken Alfredo", 15.99, "Pasta in creamy Alfredo sauce"),
        MainCourse("Vegetable Stir Fry", 13.99, "Mixed vegetables in soy glaze"),
        MainCourse("Steak Medium Rare", 24.99, "200g ribeye with roasted vegetables"),
    ]
    mains[1].add_allergen("Gluten")
    mains[2].add_allergen("Dairy")
    menu.extend(mains)

    desserts = [
        Dessert("Tiramisu", 7.99, "Classic Italian coffee dessert"),
        Dessert("Chocolate Lava Cake", 8.99, "Warm chocolate cake with ice cream"),
        Dessert("Ice Cream Trio", 6.99, "Vanilla, chocolate, and strawberry"),
    ]
    desserts[1].add_allergen("Dairy")
    desserts[1].add_allergen("Gluten")
    menu.extend(desserts)

    beverages = [
        Beverage("Still Water", 2.50, "500ml bottled water"),
        Beverage("Sparkling Water", 2.50, "500ml sparkling water"),
        Beverage("Soft Drink", 3.50, "Choice of Coke, Sprite, or Fanta"),
        Beverage("Fresh Orange Juice", 4.99, "Freshly squeezed orange juice"),
        Beverage("Espresso", 3.00, "Single shot espresso"),
        Beverage("Cappuccino", 4.00, "Espresso with steamed milk foam"),
    ]
    beverage_names = [b.name for b in beverages]
    menu.extend(beverages)

    combo = ComboMeal("Date Night Special", "Starter + 2 Mains + Dessert", 0.15)
    combo.add_item(starters[0])
    combo.add_item(mains[0])
    combo.add_item(mains[3])
    combo.add_item(desserts[0])
    menu.append(combo)

    family = ComboMeal("Family Feast", "4 Mains + 4 Sides + 4 Drinks", 0.20)
    family.add_item(mains[1])
    family.add_item(mains[2])
    family.add_item(mains[3])
    family.add_item(mains[4])
    family.add_item(beverages[0])
    family.add_item(beverages[2])
    family.add_item(beverages[3])
    family.add_item(beverages[4])
    menu.append(family)

    return menu


def create_tables() -> list[Table]:
    return [
        Table(1, 2), Table(2, 2), Table(3, 4),
        Table(4, 4), Table(5, 6), Table(6, 6),
        Table(7, 8), Table(8, 2),
    ]


def create_staff() -> tuple[list[Waiter], list[Chef], list[Cashier], list[Manager]]:
    waiters = [Waiter("W01", "Alice"), Waiter("W02", "Bob"), Waiter("W03", "Carol")]
    chefs = [Chef("C01", "David"), Chef("C02", "Eve")]
    cashiers = [Cashier("CA01", "Frank")]
    managers = [Manager("M01", "Grace")]
    return waiters, chefs, cashiers, managers
