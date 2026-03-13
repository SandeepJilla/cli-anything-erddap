"""Export and format results in multiple formats."""
import csv
import io
import json
from datetime import datetime
from typing import Any, Dict, List, Optional


class Exporter:
    """Export results in multiple formats."""

    def __init__(self, status: str = "success", command: str = "") -> None:
        """Initialize exporter.

        Args:
            status: Status (success, error, warning)
            command: Command name

        """
        self.status: str = status
        self.command: str = command

    def export_json(
        self,
        data: Optional[Dict[str, Any]] = None,
        error: Optional[Dict[str, str]] = None,
    ) -> str:
        """Export as JSON.

        Args:
            data: Result data
            error: Error information

        Returns:
            JSON string

        """
        response = {
            "status": self.status,
            "command": self.command,
            "data": data,
            "error": error,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        return json.dumps(response, indent=2, default=str)

    def export_json_array(self, items: List[Dict[str, Any]]) -> str:
        """Export list as JSON array.

        Args:
            items: List of items

        Returns:
            JSON array string

        """
        return json.dumps(items, indent=2, default=str)

    def export_text(self, data: Dict[str, Any]) -> str:
        """Export as human-readable text.

        Args:
            data: Data to export

        Returns:
            Formatted text string

        """
        lines: List[str] = []

        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"{key}:")
                for k, v in value.items():
                    lines.append(f"  {k}: {v}")
            elif isinstance(value, list):
                lines.append(f"{key}:")
                for item in value:
                    if isinstance(item, dict):
                        for k, v in item.items():
                            lines.append(f"  {k}: {v}")
                        lines.append("")
                    else:
                        lines.append(f"  - {item}")
            else:
                lines.append(f"{key}: {value}")

        return "\n".join(lines)

    def export_csv(self, data: List[Dict[str, Any]]) -> str:
        """Export as CSV.

        Args:
            data: List of dictionaries

        Returns:
            CSV string

        """
        if not data:
            return ""

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
        return output.getvalue()

    def export_table(
        self,
        headers: List[str],
        rows: List[List[Any]],
        max_width: int = 80,
    ) -> str:
        """Export as formatted table.

        Args:
            headers: Column headers
            rows: Table rows
            max_width: Maximum line width

        Returns:
            Formatted table string

        """
        lines: List[str] = []

        # Calculate column widths
        col_widths: List[int] = [len(h) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                col_widths[i] = max(col_widths[i], len(str(cell)))

        # Create separator
        separator = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

        # Header
        lines.append(separator)
        header_row = "|" + "|".join(
            f" {h:<{col_widths[i]}} " for i, h in enumerate(headers)
        )
        header_row += "|"
        lines.append(header_row)
        lines.append(separator)

        # Rows
        for row in rows:
            row_str = "|" + "|".join(
                f" {str(cell):<{col_widths[i]}} " for i, cell in enumerate(row)
            )
            row_str += "|"
            lines.append(row_str)

        lines.append(separator)
        return "\n".join(lines)

    @staticmethod
    def format_error(code: str, message: str, suggestion: str = "") -> Dict[str, str]:
        """Format error response.

        Args:
            code: Error code
            message: Error message
            suggestion: Optional suggestion for fixing

        Returns:
            Error dictionary

        """
        error: Dict[str, str] = {
            "code": code,
            "message": message,
        }
        if suggestion:
            error["suggestion"] = suggestion
        return error
