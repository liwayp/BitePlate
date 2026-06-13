import sys
from datetime import datetime

from models.menu_item import MenuItem, MainCourse
from models.combo_meal import ComboMeal
from models.order import Order, OrderItem
from models.table import Table, TableStatus
from models.staff import Staff, Waiter, Chef, Cashier, Manager, StaffRole
from models.bill import Bill
from models.reservation import Reservation
from patterns.command import PrepareOrderCommand, CancelOrderCommand, KitchenQueue
from patterns.singleton import OrderHistoryLog, OrderRecord
from patterns.strategy import StandardPricing, HappyHourPricing, LoyaltyCardPricing, PricingStrategy
from patterns.observer import AllergyAlertSubject, WaiterNotifier, KitchenNotifier, ManagerNotifier
from patterns.adapter import LegacyKitchenDisplay, KitchenDisplayAdapter
from services.staff_permissions import StaffPermissions, PermissionError
from services.data_preloader import create_menu, create_tables, create_staff
from services.order_service import estimate_prep_minutes, format_ready_time, format_elapsed, remaining_minutes
from services.table_service import TableService
from services.billing_service import BillingService
from services.kitchen_service import KitchenService
from db.database import init_db


class BitePlateApp:
    def __init__(self):
        init_db()
        self._menu = create_menu()
        self._waiters, self._chefs, self._cashiers, self._managers = create_staff()
        self._table_service = TableService()
        self._billing_service = BillingService()
        self._kitchen_service = KitchenService()
        self._history = OrderHistoryLog()
        self._orders: dict[int, Order] = {}
        self._current_staff: Staff | None = None
        self._pricing_strategy: PricingStrategy = StandardPricing()
        self._allergy_subject = AllergyAlertSubject()
        self._legacy_display = KitchenDisplayAdapter(LegacyKitchenDisplay("KDS-001"))
        self._reservations: list[Reservation] = []

    def _clear_screen(self):
        print("\n" + "=" * 60)

    def _print_header(self):
        print("  B I T E P L A T E    S R M S")
        print("  Smart Restaurant Management System")
        print("=" * 60)

    def _input_int(self, prompt: str, min_val: int = 1, max_val: int | None = None) -> int:
        while True:
            try:
                val = int(input(prompt))
                if val < min_val:
                    print(f"Value must be at least {min_val}.")
                    continue
                if max_val and val > max_val:
                    print(f"Value must be at most {max_val}.")
                    continue
                return val
            except ValueError:
                print("Invalid input. Please enter a number.")

    def _input_choice(self, prompt: str, options: list[str]) -> int:
        print(prompt)
        for i, opt in enumerate(options, 1):
            print(f"  {i}. {opt}")
        while True:
            try:
                choice = int(input("Enter choice: "))
                if 1 <= choice <= len(options):
                    return choice
                print(f"Please enter a number between 1 and {len(options)}.")
            except ValueError:
                print("Invalid input. Please enter a number.")

    def run(self):
        while True:
            self._clear_screen()
            self._print_header()
            if self._current_staff:
                print(f"  Logged in as: {self._current_staff}")
                strategy_name = type(self._pricing_strategy).__name__
                print(f"  Pricing: {strategy_name}")
            print("-" * 60)
            print("  1. Login")
            print("  2. View Menu")
            print("  3. View Tables")
            print("  4. Seat Customer (Waiter/Manager)")
            print("  5. Take Order (Waiter/Manager)")
            print("  6. Kitchen Dashboard (Chef/Manager/Waiter)")
            print("  7. Start Preparing Next Order (Chef/Manager)")
            print("  8. Complete Order (Chef/Manager)")
            print("  9. Undo Last Kitchen Command (Manager)")
            print(" 10. Generate Bill (Cashier/Waiter/Manager)")
            print(" 11. Split Bill (Cashier/Manager)")
            print(" 12. View Order History (Manager/Cashier)")
            print(" 13. Make Reservation (Waiter/Manager)")
            print(" 14. View Reservations")
            print(" 15. Trigger Allergy Alert Demo")
            print(" 16. Test Legacy Kitchen Display")
            print(" 17. Change Pricing Strategy (Manager)")
            print(" 18. Analytics Dashboard (Manager)")
            print("  0. Exit")
            print("-" * 60)

            if self._current_staff is None:
                choice = self._input_int("Select option: ", 0, 18)
                if choice == 1:
                    self._login()
                elif choice == 2:
                    self._show_menu()
                elif choice == 3:
                    self._show_tables()
                elif choice == 0:
                    print("Goodbye!")
                    sys.exit(0)
                else:
                    print("Please login first. Press Enter to continue...")
                    input()
                continue

            choice = self._input_int("Select option: ", 0, 19)

            try:
                if choice == 1:
                    self._login()
                elif choice == 2:
                    self._show_menu()
                elif choice == 3:
                    self._show_tables()
                elif choice == 4:
                    self._seat_customer()
                elif choice == 5:
                    self._take_order()
                elif choice == 6:
                    self._view_kitchen_queue()
                elif choice == 7:
                    self._prepare_order()
                elif choice == 8:
                    self._complete_order()
                elif choice == 9:
                    self._undo_command()
                elif choice == 10:
                    self._generate_bill()
                elif choice == 11:
                    self._split_bill()
                elif choice == 12:
                    self._view_history()
                elif choice == 13:
                    self._make_reservation()
                elif choice == 14:
                    self._view_reservations()
                elif choice == 15:
                    self._allergy_alert_demo()
                elif choice == 16:
                    self._test_legacy_display()
                elif choice == 17:
                    self._change_pricing()
                elif choice == 18:
                    self._analytics_dashboard()
                elif choice == 0:
                    print("Goodbye!")
                    sys.exit(0)
            except PermissionError as e:
                print(f"Access Denied: {e}")
            except Exception as e:
                print(f"Error: {e}")

            print("\nPress Enter to continue...")
            input()

    def _login(self):
        print("\n--- Login ---")
        print("Choose role:")
        print("  1. Waiter")
        print("  2. Chef")
        print("  3. Cashier")
        print("  4. Manager")
        role_choice = self._input_int("Select role: ", 1, 4)

        role_map = {1: self._waiters, 2: self._chefs, 3: self._cashiers, 4: self._managers}
        role_class = {1: "Waiter", 2: "Chef", 3: "Cashier", 4: "Manager"}
        staff_list = role_map[role_choice]

        print(f"\nAvailable {role_class[role_choice]}s:")
        for i, s in enumerate(staff_list, 1):
            print(f"  {i}. {s.name} ({s.staff_id})")

        staff_idx = self._input_int("Select staff member: ", 1, len(staff_list))
        self._current_staff = staff_list[staff_idx - 1]
        print(f"Logged in as {self._current_staff}")

    def _show_menu(self):
        print("\n--- Menu ---")
        print("  ── Individual Items ──")
        for i, item in enumerate(self._menu, 1):
            if isinstance(item, ComboMeal):
                continue
            allergens = ""
            if item.allergens:
                allergens = f" [ALLERGENS: {', '.join(item.allergens)}]"
            print(f"  {i:2}. {item}{allergens}")
        print("  ── Combo Meals ──")
        for i, item in enumerate(self._menu, 1):
            if isinstance(item, ComboMeal):
                print(f"  {i:2}. {item}")

    def _show_tables(self):
        print("\n--- Table Status ---")
        for table in self._table_service.get_all():
            print(f"  {table}")

    def _get_table(self, table_num: int) -> Table:
        table = self._table_service.get_by_number(table_num)
        if not table:
            raise RuntimeError(f"Table {table_num} not found.")
        return table

    def _seat_customer(self):
        StaffPermissions.require(self._current_staff.role, "seat_table")
        self._show_tables()
        table_num = self._input_int("Enter table number to seat: ", 1, 8)
        self._table_service.seat(table_num)
        print(f"Customer seated at Table {table_num}.")

    def _take_order(self):
        StaffPermissions.require(self._current_staff.role, "take_order")
        self._show_tables()
        table_num = self._input_int("Enter table number: ", 1, 8)

        table = self._get_table(table_num)
        if table.status not in (TableStatus.OCCUPIED, TableStatus.FREE, TableStatus.RESERVED):
            print(f"Cannot take order: table is {table.status.value}.")
            return
        if table.status == TableStatus.FREE:
            self._table_service.seat(table_num)

        order = Order(table_num, self._current_staff.staff_id)

        while True:
            self._show_menu()
            print("\nEnter item number to add (0 to finish):")
            item_choice = self._input_int("Item number: ", 0, len(self._menu))
            if item_choice == 0:
                break
            qty = self._input_int("Quantity: ")
            menu_item = self._menu[item_choice - 1]
            order.add_item(OrderItem(menu_item, qty))
            print(f"Added {menu_item.name} x{qty}")

        if not order.items:
            print("No items ordered.")
            return

        if self._current_staff.role in (StaffRole.WAITER, StaffRole.MANAGER):
            order.confirm()
            total = self._pricing_strategy.calculate_total(order.total)
            record = OrderRecord(
                order.order_id, order.table_number,
                self._current_staff.staff_id,
                [f"{oi.menu_item.name} x{oi.quantity}" for oi in order.items],
                total,
            )
            self._history.append(record)

            items_summary = ", ".join(f"{oi.menu_item.name} x{oi.quantity}" for oi in order.items)
            self._kitchen_service.add_order(
                table_num, order.order_id,
                [{"name": oi.menu_item.name, "qty": oi.quantity} for oi in order.items],
                items_summary, self._current_staff.name,
                [oi.menu_item for oi in order.items]
            )
            print(f"Order confirmed. Total after pricing: ${total:.2f}")
            self._orders[table_num] = order
        else:
            print("Order recorded (pending confirmation).")

    def _view_kitchen_queue(self):
        StaffPermissions.require(self._current_staff.role, "view_kitchen_queue")
        pending = self._kitchen_service.get_pending()
        preparing = self._kitchen_service.get_preparing()
        completed = self._kitchen_service.get_completed()

        print(f"\n--- Kitchen Dashboard ---")
        print(f"  Pending: {len(pending)} | In Progress: {len(preparing)} | Completed: {len(completed)}")

        if pending:
            print(f"\n  ⏳ Pending Orders:")
            for o in pending:
                items_str = ", ".join(f"{i['name']} x{i['qty']}" for i in o["order_items"])
                print(f"    Table {o['table_num']} | {o['elapsed']} | Est ready: {o['ready_time']}")
                print(f"      {items_str}")

        if preparing:
            print(f"\n  🔪 In Progress:")
            for o in preparing:
                started = format_elapsed(o["started_at"])
                items_str = ", ".join(f"{i['name']} x{i['qty']}" for i in o["order_items"])
                print(f"    Table {o['table_num']} | Started {started} | ~{o['remaining']} min remaining")
                print(f"      {items_str}")

        if completed:
            print(f"\n  ✅ Completed (last 5):")
            for o in completed[-5:]:
                print(f"    Table {o['table_num']} — {o['items_summary']}")

    def _prepare_order(self):
        StaffPermissions.require(self._current_staff.role, "prepare_order")
        pending = self._kitchen_service.get_pending()
        if not pending:
            print("No pending orders to prepare.")
            return
        target = pending[0]
        order = self._kitchen_service.start_order(target["table_num"], self._current_staff.name)
        if order:
            print(f"Started preparing Order {order['order_id']} for Table {order['table_num']}")
            print(f"Estimated ready at {order['ready_time']}")

    def _complete_order(self):
        StaffPermissions.require(self._current_staff.role, "prepare_order")
        preparing = self._kitchen_service.get_preparing()
        if not preparing:
            print("No orders currently being prepared.")
            return
        print("\n--- Select order to mark complete ---")
        for i, o in enumerate(preparing, 1):
            print(f"  {i}. Table {o['table_num']} — {o['items_summary']}")
        choice = self._input_int("Mark complete: ", 1, len(preparing))
        target = preparing[choice - 1]
        self._kitchen_service.complete_order(target["table_num"])
        print(f"Order for Table {target['table_num']} marked as complete!")

    def _undo_command(self):
        StaffPermissions.require(self._current_staff.role, "undo_command")
        if not self._kitchen_service.can_undo():
            print("No commands to undo.")
            return
        result = self._kitchen_service.undo_last()
        print(result)

    def _generate_bill(self):
        StaffPermissions.require(self._current_staff.role, "view_bill")
        table_num = self._input_int("Enter table number: ", 1, 8)

        bill = self._billing_service.get_bill(table_num)
        if not bill:
            if table_num in self._orders:
                bill = self._billing_service.create_bill_from_order(table_num, self._orders[table_num])
                print(f"Bill created for Table {table_num}.")
            else:
                print(f"No order found for Table {table_num}. Please take an order first.")
                return

        print(f"\n{bill}")
        if not bill.paid:
            confirm = input("Mark as paid? (y/n): ").lower()
            if confirm == 'y':
                self._billing_service.mark_paid(table_num)
                print("Bill marked as paid.")
                self._table_service.clear(table_num)
                self._table_service.reset(table_num)
                print("Table cleared.")

    def _split_bill(self):
        StaffPermissions.require(self._current_staff.role, "split_bill")
        table_num = self._input_int("Enter table number: ", 1, 8)
        shares = self._billing_service.split_bill(table_num, 1)
        if not shares:
            print(f"No bill found for Table {table_num}.")
            return
        num_guests = self._input_int("Number of guests to split between: ", 1)
        shares = self._billing_service.split_bill(table_num, num_guests)
        print(f"\nBill split between {num_guests} guests:")
        for i, share in enumerate(shares, 1):
            print(f"  Guest {i}: ${share:.2f}")

    def _view_history(self):
        StaffPermissions.require(self._current_staff.role, "view_history")
        print(f"\n--- Order History Log ({len(self._history)} records) ---")
        for record in self._history:
            print(f"  {record}")

    def _make_reservation(self):
        StaffPermissions.require(self._current_staff.role, "make_reservation")
        customer = input("Customer name: ")
        if not customer.strip():
            print("Customer name is required.")
            return
        table_num = self._input_int("Table number: ", 1, 8)
        party_size = self._input_int("Party size: ")
        print("Reservation time:")
        year = self._input_int("  Year (e.g. 2026): ", 2024, 2030)
        month = self._input_int("  Month (1-12): ", 1, 12)
        day = self._input_int("  Day: ", 1, 31)
        hour = self._input_int("  Hour (0-23): ", 0, 23)
        minute = self._input_int("  Minute (0-59): ", 0, 59)

        try:
            res_time = datetime(year, month, day, hour, minute)
        except ValueError as e:
            print(f"Invalid date/time: {e}")
            return

        rid = f"RES-{res_time.strftime('%Y%m%d%H%M')}-{table_num}"
        reservation = Reservation(rid, customer, table_num, party_size, res_time)
        self._reservations.append(reservation)

        try:
            self._table_service.reserve(table_num)
        except RuntimeError:
            pass
        print(f"Reservation created: {reservation}")

    def _view_reservations(self):
        print(f"\n--- Reservations ({len(self._reservations)}) ---")
        for res in self._reservations:
            print(f"  {res}")

    def _allergy_alert_demo(self):
        print("\n--- Allergy Alert Demo (Observer Pattern) ---")
        waiter_obs = WaiterNotifier("Alice")
        chef_obs = KitchenNotifier("David")
        manager_obs = ManagerNotifier("Grace")

        self._allergy_subject.attach(waiter_obs)
        self._allergy_subject.attach(chef_obs)
        self._allergy_subject.attach(manager_obs)

        self._allergy_subject.trigger_alert("Gluten", "Beef Burger", 3)

        print(f"\n{waiter_obs}")
        print(f"{chef_obs}")
        print(f"{manager_obs}")

        self._allergy_subject.detach(waiter_obs)
        self._allergy_subject.detach(chef_obs)
        self._allergy_subject.detach(manager_obs)

    def _test_legacy_display(self):
        print("\n--- Legacy Kitchen Display Demo (Adapter Pattern) ---")
        result1 = self._legacy_display.send_order("ORD-001", ["Burger", "Fries"], 3)
        result2 = self._legacy_display.send_cancellation("ORD-002", "Out of stock")
        result3 = self._legacy_display.send_alert("Fire drill - clear kitchen")
        print(f"  {result1}")
        print(f"  {result2}")
        print(f"  {result3}")

    def _change_pricing(self):
        StaffPermissions.require(self._current_staff.role, "manage_menu")
        print("\n--- Change Pricing Strategy ---")
        print("  1. Standard Pricing")
        print("  2. Happy Hour (20% off)")
        print("  3. Loyalty Card (10% off + free drink)")
        choice = self._input_int("Select pricing: ", 1, 3)
        strategies = {
            1: StandardPricing(),
            2: HappyHourPricing(),
            3: LoyaltyCardPricing(),
        }
        self._pricing_strategy = strategies[choice]
        print(f"Pricing strategy changed to {type(self._pricing_strategy).__name__}")

    def _analytics_dashboard(self):
        StaffPermissions.require(self._current_staff.role, "view_analytics")
        print("\n--- Analytics Dashboard ---")
        print(f"  Total Orders: {len(self._history)}")
        print(f"  Total Revenue: ${self._history.total_revenue:.2f}")
        print(f"  Average Spend Per Table: ${self._history.average_spend_per_table:.2f}")
        print(f"  Most Frequent Item: {self._history.most_frequent_item or 'N/A'}")
        print(f"  Top 5 Items:")
        for item, count in self._history.top_items(5):
            print(f"    - {item}: ordered {count} times")


def main():
    app = BitePlateApp()
    app.run()


if __name__ == "__main__":
    main()
