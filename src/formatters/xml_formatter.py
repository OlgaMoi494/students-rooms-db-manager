import xml.etree.ElementTree as ET
from typing import Any, Dict, List

from .base_formatter import BaseFormatter
from .output_format import OutputFormat


class XmlFormatter(BaseFormatter):
    @property
    def format(self) -> OutputFormat:
        return OutputFormat.XML

    def format_results(self, results_dict: Dict[str, List[Dict[str, Any]]]) -> str:
        root = ET.Element("results")

        for query_name, query_results in results_dict.items():
            query_element = ET.SubElement(root, query_name)

            for row in query_results:
                row_element = ET.SubElement(query_element, "row")

                for field_name, value in row.items():
                    field_element = ET.SubElement(row_element, field_name)
                    field_element.text = str(value)

        return ET.tostring(root, encoding="unicode")
