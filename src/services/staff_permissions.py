from models.staff import StaffRole


class PermissionError(Exception):
    pass


class StaffPermissions:
    _permissions: dict[StaffRole, set[str]] = {
        StaffRole.WAITER: {
            "seat_table", "take_order", "modify_order", "view_menu",
            "view_kitchen_queue", "view_bill", "make_reservation",
        },
        StaffRole.CHEF: {
            "view_kitchen_queue", "prepare_order", "reprioritise_queue",
            "view_menu", "view_orders",
        },
        StaffRole.CASHIER: {
            "view_bill", "close_bill", "split_bill", "add_tip",
            "view_orders", "view_history",
        },
        StaffRole.MANAGER: {
            "seat_table", "take_order", "modify_order", "view_menu",
            "view_kitchen_queue", "prepare_order", "reprioritise_queue",
            "view_bill", "close_bill", "split_bill", "add_tip",
            "view_orders", "view_history", "manage_staff",
            "make_reservation", "view_analytics", "manage_menu",
            "undo_command",
        },
    }

    @classmethod
    def check_permission(cls, role: StaffRole, action: str) -> bool:
        return action in cls._permissions.get(role, set())

    @classmethod
    def require(cls, role: StaffRole, action: str):
        if not cls.check_permission(role, action):
            raise PermissionError(
                f"Staff role '{role.value}' does not have permission to '{action}'"
            )
