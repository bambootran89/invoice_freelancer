__author__ = 'bamboo'
from EntitiesExtractor.template_parsing import format
import json

if __name__ == '__main__':
    folder_templates = "./templates"
    sample = "sample/dongdingfz.pdf"
    result, raw = format(sample, folder_templates=folder_templates)
    print("formated: ",json.dumps(result, indent=4, default=str, ensure_ascii=False))
    print("raw: ", json.dumps(raw, indent=4, default=str, ensure_ascii=False))
