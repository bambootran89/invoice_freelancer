__author__ = 'bamboo'
from InvoiceExtractor.template_parsing import format
import json

if __name__ == '__main__':
    folder_templates = "./templates"
    sample = "sample/marketspace_invoice.pdf"
    result = format(sample, folder_templates=folder_templates)
    print("formated: ",json.dumps(result, indent=4, default=str, ensure_ascii=False))
