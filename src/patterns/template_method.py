from abc import ABC, abstractmethod
from datetime import datetime


class ReportGenerator(ABC):
    def generate(self, data: dict) -> bytes:
        self._prepare_data(data)
        content = self._build_content(data)
        return self._finalize(content, data)

    @abstractmethod
    def _prepare_data(self, data: dict):
        pass

    @abstractmethod
    def _build_content(self, data: dict) -> str:
        pass

    @abstractmethod
    def _finalize(self, content: str, data: dict) -> bytes:
        pass

    @abstractmethod
    def get_content_type(self) -> str:
        pass

    @abstractmethod
    def get_extension(self) -> str:
        pass


class CSVReportGenerator(ReportGenerator):
    def _prepare_data(self, data: dict):
        data.setdefault("generated_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def _build_content(self, data: dict) -> str:
        lines = []
        lines.append(f"BitePlate Report - Generated: {data['generated_at']}")
        lines.append("")

        if "summary" in data:
            lines.append("=== SUMMARY ===")
            for key, value in data["summary"].items():
                lines.append(f"{key},{value}")
            lines.append("")

        if "orders" in data:
            lines.append("=== ORDERS ===")
            lines.append("order_id,table_number,staff_id,total,timestamp")
            for order in data["orders"]:
                lines.append(f"{order['order_id']},{order['table_number']},{order['staff_id']},{order['total']},{order['timestamp']}")
            lines.append("")

        if "top_items" in data:
            lines.append("=== TOP ITEMS ===")
            lines.append("item,count")
            for item, count in data["top_items"]:
                lines.append(f"{item},{count}")

        return "\n".join(lines)

    def _finalize(self, content: str, data: dict) -> bytes:
        return content.encode("utf-8")

    def get_content_type(self) -> str:
        return "text/csv"

    def get_extension(self) -> str:
        return "csv"


class TextReportGenerator(ReportGenerator):
    def _prepare_data(self, data: dict):
        data.setdefault("generated_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def _build_content(self, data: dict) -> str:
        lines = []
        lines.append("=" * 60)
        lines.append("  BITEPLATE RESTAURANT REPORT")
        lines.append(f"  Generated: {data['generated_at']}")
        lines.append("=" * 60)
        lines.append("")

        if "summary" in data:
            lines.append("--- SUMMARY ---")
            for key, value in data["summary"].items():
                lines.append(f"  {key}: {value}")
            lines.append("")

        if "orders" in data:
            lines.append(f"--- ORDERS ({len(data['orders'])}) ---")
            for order in data["orders"]:
                lines.append(f"  [{order['timestamp']}] Order {order['order_id']}")
                lines.append(f"    Table: {order['table_number']} | Staff: {order['staff_id']} | Total: ${order['total']:.2f}")
            lines.append("")

        if "top_items" in data:
            lines.append("--- TOP ITEMS ---")
            for i, (item, count) in enumerate(data["top_items"], 1):
                lines.append(f"  {i}. {item}: ordered {count} times")

        lines.append("")
        lines.append("=" * 60)
        return "\n".join(lines)

    def _finalize(self, content: str, data: dict) -> bytes:
        return content.encode("utf-8")

    def get_content_type(self) -> str:
        return "text/plain"

    def get_extension(self) -> str:
        return "txt"
