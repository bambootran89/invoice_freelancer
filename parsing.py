__author__ = 'bamboo'
from EntitiesExtractor.custom_in2data import extract_data
from EntitiesExtractor.custom_in2data.extract.loader import read_templates
import json

if __name__ == '__main__':
    templates = read_templates("templates")
    result = extract_data("sample/dongdingfz.pdf", templates=templates)
    print(json.dumps(result, indent=4, default=str, ensure_ascii=False))
