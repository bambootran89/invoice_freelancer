__author__ = 'bamboo'
from invoice2data import extract_data
from invoice2data.extract.loader import read_templates


if __name__ == '__main__':
    templates = read_templates("/home/cuongth/dev/invoice/templates")
    result = extract_data("/home/cuongth/dev/invoice/sample/olam_invoice.pdf", templates=templates)
    print(result)
