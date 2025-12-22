from abc import ABC, abstractmethod
import os
from datetime import datetime


class BaseFormatter(ABC):

    @abstractmethod
    def format_results(self, results_dict):
        pass

    @abstractmethod
    def get_file_extension(self):
        pass

    def save_reports(self, results_dict, output_dir='reports'):
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        extension = self.get_file_extension()
        
        for query_name, query_result in results_dict.items():
            single_result = {query_name: query_result}
            formatted_output = self.format_results(single_result)
            
            filename = f"{query_name}_{timestamp}.{extension}"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(formatted_output)
            
            print(f"Saved: {filepath}")
        