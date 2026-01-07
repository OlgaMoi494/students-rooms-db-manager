from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .base_formatter import BaseFormatter


class OutputFormat(Enum):
    JSON = "json"
    XML = "xml"

    def get_formatter(self) -> "BaseFormatter":
        from .json_formatter import JsonFormatter
        from .xml_formatter import XmlFormatter

        formatters = {OutputFormat.JSON: JsonFormatter, OutputFormat.XML: XmlFormatter}

        formatter_class = formatters.get(self)
        if formatter_class is None:
            raise ValueError(f"No formatter found for format: {self}")

        return formatter_class()
