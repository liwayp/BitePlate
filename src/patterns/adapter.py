class LegacyKitchenDisplay:
    def __init__(self, device_id: str):
        self._device_id = device_id
        self._buffer: list[str] = []

    def send_legacy_format(self, data: str) -> str:
        formatted = f"LEGACY-DEVICE[{self._device_id}]: {data}"
        self._buffer.append(formatted)
        return f"Sent to legacy display: {formatted}"

    def get_buffer(self) -> list[str]:
        return list(self._buffer)


class KitchenDisplayAdapter:
    def __init__(self, legacy_display: LegacyKitchenDisplay):
        self._legacy_display = legacy_display

    def send_order(self, order_id: str, items: list[str], table_number: int) -> str:
        items_str = " | ".join(items)
        data = f"ORDER:{order_id}|TABLE:{table_number}|ITEMS:{items_str}"
        return self._legacy_display.send_legacy_format(data)

    def send_cancellation(self, order_id: str, reason: str) -> str:
        data = f"CANCEL:{order_id}|REASON:{reason}"
        return self._legacy_display.send_legacy_format(data)

    def send_alert(self, message: str) -> str:
        data = f"ALERT:{message}"
        return self._legacy_display.send_legacy_format(data)
