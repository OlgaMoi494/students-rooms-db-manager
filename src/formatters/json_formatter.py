import json 
from decimal import Decimal
from .base_formatter import BaseFormatter


class JsonFormatter(BaseFormatter):

    def format_results(self, results_dict):
        def decimal_serializer(obj):
            if isinstance(obj, Decimal):
                return float(obj)
            raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
        
        return json.dumps(results_dict, ensure_ascii=False, indent=2, default=decimal_serializer)
    
    def get_file_extension(self):
        return 'json'   
