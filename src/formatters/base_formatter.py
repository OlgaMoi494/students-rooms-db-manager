import os
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List

from .output_format import OutputFormat


class BaseFormatter(ABC):
    @property
    @abstractmethod
    def format(self) -> OutputFormat:
        pass

    @abstractmethod
    def format_results(self, results_dict: Dict[str, List[Dict[str, Any]]]) -> str:
        pass

    def get_file_extension(self) -> str:
        return self.format.value

    def save_reports(
        self, results_dict: Dict[str, List[Dict[str, Any]]], output_dir: str = "reports"
    ) -> None:
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        extension = self.get_file_extension()

        for query_name, query_result in results_dict.items():
            single_result = {query_name: query_result}
            formatted_output = self.format_results(single_result)

            filename = f"{query_name}_{timestamp}.{extension}"
            filepath = os.path.join(output_dir, filename)

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(formatted_output)

            print(f"Saved: {filepath}")
