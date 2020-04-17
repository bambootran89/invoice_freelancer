__author__ = 'bamboo'

import re

from EntitiesExtractor.in2data import extract_data
from EntitiesExtractor.in2data.extract.loader import read_templates


def filter_date(obj, threshold=4):
    if isinstance(obj, str):
        if len(re.sub(r"\s{%s}" % threshold, " ", obj)) != len(obj):
            return ""
        return obj.strip()
    else:
        return obj


def format(sample, folder_templates="templates"):
    templates = read_templates(folder_templates)
    ic2d = extract_data(sample, templates=templates)
    output = {}
    output['type'] = ic2d.get('type', "Invoice")

    key_accountInfo = ['buyerName', 'sellerName', 'sellerAddress', 'buyerAddress']
    accountInfo = {}
    for key in key_accountInfo:
        if key in ic2d:
            accountInfo[key] = filter_date(ic2d.get(key))
    if len(accountInfo) > 0:
        output['accountInfo'] = accountInfo

    key_shipInfo = ['placeOfDelivery', 'shipToName', 'shipToAddress', 'wareHouseRelease',
                    'cartonCount',
                    'packingType']
    shipInfo = {}
    for key in key_shipInfo:
        if key in ic2d:
            shipInfo[key] = filter_date(ic2d.get(key))

    if len(shipInfo) > 0:
        output['shipInfo'] = shipInfo

    key_GoodsSourceInfo = ['fdaRegistrationNo', 'orderNo', 'PONo', 'releaseDate',
                           'billOfLandingRef',
                           'terms', 'supplierName', 'supplierAddress', 'containerNo']
    GoodsSourceInfo = {}
    for key in key_GoodsSourceInfo:
        if key in ic2d:
            GoodsSourceInfo[key] = filter_date(ic2d.get(key))

    if len(GoodsSourceInfo) > 0:
        output['GoodsSourceInfo'] = GoodsSourceInfo

    key_TransactionInfo = ['number', 'amount', 'date', 'paymentTerms', 'generalTerms', 'currency']
    TransactionInfo = {}
    for key in key_TransactionInfo:
        ic_key = key
        if ic_key == 'number':
            ic_key = "invoice_number"
        if ic_key in ic2d:
            TransactionInfo[key] = filter_date(ic2d.get(ic_key))

    if len(TransactionInfo) > 0:
        output['TransactionInfo'] = TransactionInfo

    key_itemSummary = ['totalAmount', 'taxPercent', 'taxAmount', 'shippingCharges',
                       'handlingCharges']
    itemSummary = {}
    for key in key_itemSummary:
        ic_key = key
        if ic_key == 'totalAmount':
            ic_key = "amount"
        if ic_key in ic2d:
            itemSummary[key] = filter_date(ic2d.get(ic_key))

    if len(itemSummary) > 0:
        output['itemSummary'] = itemSummary

    key_paymentSummary = ['paymentType', 'Amout', 'reference', 'authorizationCode', 'status']
    paymentSummary = {}
    for key in key_paymentSummary:
        ic_key = key
        if ic_key == 'Amout':
            ic_key = "amount"
        if ic_key in ic2d:
            paymentSummary[key] = filter_date(ic2d.get(ic_key))

    if len(paymentSummary) > 0:
        output['paymentSummary'] = paymentSummary
    if 'lines' in ic2d:
        lines = ic2d.get('lines')
        process_lines = []
        if "break_line" in ic2d:
            col = ic2d.get('break_line')
            for i in range(len(lines)):
                item = lines[i]
                max_index = 0
                for key in item:
                    if key in col:
                        item[key] = item[key].split("\n")
                        if len(item[key]) > max_index:
                            max_index = len(item[key])
                if max_index == 0:
                    process_lines.append(item)
                else:

                    for i in range(0, max_index, 1):
                        if i == 0:
                            it = {c: item[c][0] if isinstance(item[c], list) else item[c] for c in
                                  item}
                        else:
                            it = {c: item[c][i] for c in col}
                        process_lines.append(it)

            output['items'] = process_lines

        else:
            output['items'] = lines

    return output, ic2d
