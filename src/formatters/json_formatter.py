import json
from decimal import Decimal
from typing import Any, Dict, List

from .base_formatter import BaseFormatter
from .output_format import OutputFormat


class JsonFormatter(BaseFormatter):
    @property
    def format(self) -> OutputFormat:
        return OutputFormat.JSON

    def format_results(self, results_dict: Dict[str, List[Dict[str, Any]]]) -> str:
        def decimal_serializer(obj: Any):
            if isinstance(obj, Decimal):
                return float(obj)
            raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

        return json.dumps(
            results_dict, ensure_ascii=False, indent=2, default=decimal_serializer
        )
