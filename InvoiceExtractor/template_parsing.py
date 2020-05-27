__author__ = 'bamboo'

import os
import re
from datetime import datetime
from functools import cmp_to_key

from InvoiceExtractor.in2data import extract_data
from InvoiceExtractor.in2data.extract.loader import read_templates
from InvoiceExtractor.to_text import cv2json, __cmp_func, tesseract_converter


def filter_date(obj, threshold=4):
    if isinstance(obj, str):
        if len(re.sub(r"\s{%s}" % threshold, " ", obj)) != len(obj):
            return "na"
        v = re.sub("Un ited", "United", re.sub("\n", " ", obj.strip())).strip()
        if len(v) ==0 or v == "-":
            return "na"
        else:
            if v[len(v) - 1] == ")":
                return v[:len(v) - 1]
            return v
    elif isinstance(obj, datetime):
        return obj.strftime("%m/%d/%Y")
    else:
        return obj


def is_at_position(loc):
    # y1, x1, y2, x2
    normal_x = 650
    normal_y = 850
    if loc[1] <= normal_x / 3.0 and loc[0] < normal_y / 3.0:
        return "TOP_LEFT"
    elif loc[3] >= normal_x / 2.0 and loc[0] < normal_y / 3.0:
        return "TOP_RIGHT"
    elif loc[3] >= normal_x / 2.0 and loc[0] > 2 * normal_y / 3.0:
        return "BOTTOM_RIGHT"
    elif loc[1] <= normal_x / 3.0 and loc[0] > 2 * normal_y / 3.0:
        return "BOTTOM_LEFT"
    elif loc[1] <= normal_x / 3.0:
        return "LEFT"
    elif loc[3] >= normal_x / 2.0:
        return "RIGHT"
    else:
        return "MID"


def area_overlap(textline, box):
    txmin, tymin, txmax, tymax = textline
    bxmin, bymin, bxmax, bymax = box
    dx = min(txmax, bxmax) - max(txmin, bxmin)
    dy = min(tymax, bymax) - max(tymin, bymin)
    intersection = 0
    if (dx >= 0) and (dy >= 0):
        intersection = dx * dy
    area_textline = (txmax - txmin) * (tymax - tymin)

    return 1.0 * intersection / (area_textline + 1e-6)


def is_nextto_box(loc, hook_loc, type="BOTTOM", y_offset=80, x_offset=80):
    if type == "RIGHT":
        x_offset *= 3
        y_offset = y_offset / 2.0
        box = hook_loc[1], hook_loc[0] - y_offset, hook_loc[3] + x_offset, hook_loc[2] + y_offset
    elif type == 'FLAT-RIGHT':
        x_offset *= 3
        box = hook_loc[1], hook_loc[0], hook_loc[3] + x_offset, hook_loc[2] + y_offset
    else:
        box = hook_loc[1], hook_loc[0], hook_loc[3] + x_offset, hook_loc[2] + y_offset

    textline = loc[1], loc[0], loc[3], loc[2]
    if area_overlap(textline, box) > 0.90:
        return True
    else:
        return False


def format(sample, folder_templates="templates"):
    templates = read_templates(folder_templates)
    extension = sample.split(".")[-1].strip().lower()
    assert extension in ['pdf', 'jpg', 'png']
    is_image = False
    pdf_tmp = sample
    if extension != 'pdf':
        pdf_tmp = tesseract_converter(sample, is_topdf=True)
        is_image = True
    ic2d = extract_data(pdf_tmp, templates=templates)
    if extension != 'pdf':
        os.remove(pdf_tmp)

    try:

        _, raw_loc = cv2json(sample, is_image=is_image)
        if 'name' in raw_loc:
            del raw_loc['name']

        raw_loc = [[raw_loc[key]['value'], raw_loc[key]['location']] for key in raw_loc]

        raw_loc = sorted(raw_loc, key=lambda k: cmp_to_key(__cmp_func)(k[1]))
        raw_loc_RIGHT = [[value, loc] for value, loc in raw_loc if "RIGHT" in is_at_position(loc)]
        raw_loc_LEFT = [[value, loc] for value, loc in raw_loc if "LEFT" in is_at_position(loc)]
        raw_loc_TOP_LEFT = [[value, loc] for value, loc in raw_loc if
                            "TOP_LEFT" in is_at_position(loc) and len(value)>2]
        raw_loc_MID = [[value, loc] for value, loc in raw_loc if "MID" in is_at_position(loc)]

        p_loc = {
            "RIGHT": raw_loc_RIGHT,
            "LEFT": raw_loc_LEFT,
            "TOP_LEFT": raw_loc_TOP_LEFT,
            "MID": raw_loc_MID
        }

        if "rule_fields" in ic2d:
            rules = ic2d["rule_fields"]
            queue = []
            buff = {}
            for key_ic2d in rules:
                if "father" not in rules[key_ic2d]:
                    if "keyword" not in rules[key_ic2d]:
                        buff[key_ic2d] = p_loc.get(rules[key_ic2d]['rule'], [])
                        if len(buff[key_ic2d]) > 0:
                            ic2d[key_ic2d] = buff[key_ic2d][0][0]
                            hook_box = buff[key_ic2d][0]
                            buff[key_ic2d] = hook_box
                    else:
                        p1, p2 = str(rules[key_ic2d]['rule']).split("_")
                        keyword = rules[key_ic2d]['keyword']
                        hook_box = []
                        for t in p_loc[p1]:
                            if keyword in t[0]:
                                hook_box = t
                                break
                        if len(hook_box)==0:
                            continue

                        if "name" in key_ic2d.lower():

                            buff[key_ic2d] = [[value, loc] for value, loc in raw_loc
                                              if is_nextto_box(loc, hook_box[1], type=p2, y_offset=60)]
                            buff[key_ic2d] = buff[key_ic2d][1:]
                            if len(buff[key_ic2d]) > 0:
                                num = rules[key_ic2d].get('num', 1)
                                ic2d[key_ic2d] = " ".join(
                                    [item[0] for item in buff[key_ic2d]][:num])
                                hook_box = buff[key_ic2d][0]
                        else:
                            if "address" in key_ic2d.lower():
                                buff[key_ic2d] = [[value, loc] for value, loc in raw_loc
                                                  if is_nextto_box(loc, hook_box[1], type=p2,
                                                                   y_offset=90)][1:]
                                if len(buff[key_ic2d]) > 0:
                                    ic2d[key_ic2d] = re.sub(hook_box[0], "", " ".join(
                                        [value for value, loc in buff[key_ic2d]][:4]))
                            else:
                                num = rules[key_ic2d].get('num', 2)
                                buff[key_ic2d] = [[value, loc] for value, loc in raw_loc
                                                  if is_nextto_box(loc, hook_box[1], type=p2,
                                                                   y_offset=90)][1:]
                                if len(buff[key_ic2d]) > 0:
                                    ic2d[key_ic2d] = re.sub(hook_box[0], "", " ".join(
                                        [value for value, loc in buff[key_ic2d]][:num]))

                        buff[key_ic2d] = hook_box

                else:
                    queue.append(key_ic2d)
            for key_ic2d in queue:
                num = rules[key_ic2d].get('num', 4) + 1
                hook_box = buff[rules[key_ic2d]['father']]
                value_loc = [[value, loc] for value, loc in raw_loc
                             if is_nextto_box(loc, hook_box[1], type=rules[key_ic2d]['rule'])][
                            1:num]
                if len(value_loc) > 0:
                    ic2d[key_ic2d] = "\n".join([value for value, loc in value_loc])
    except:

        raise Exception()
    # print(ic2d)

    output = {}
    output['type'] = ic2d.get('type', "Invoice")

    key_accountInfo = ['buyerName', 'sellerName', 'sellerAddress', 'buyerAddress', 'sellerTel',
                       'buyerTel', 'sellerPostalCode', 'buyerPostalCode', 'sellerFax',
                       'sellerContact', 'buyerContact']
    accountInfo = {}
    for key in key_accountInfo:
        if key in ic2d:
            accountInfo[key] = filter_date(ic2d.get(key))
    if len(accountInfo) > 0:
        output['accountInfo'] = accountInfo

    key_shipInfo = ['placeOfDelivery', 'shipToName', 'shipToAddress', 'wareHouseRelease',
                    'cartonCount', "shipmentType", 'packingType']
    bool_check = ['fob', 'fas', 'cif', 'cfr']
    shipInfo = {}
    for key in key_shipInfo:
        if key in ic2d:
            shipInfo[key] = filter_date(ic2d.get(key))
    for b in bool_check:
        if b in ic2d:
            shipInfo['shipmentType'] = str(b).upper()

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

    key_TransactionInfo = ['typeRefNo', 'amount', 'date', 'paymentTerms', 'generalTerms',
                           'currency']
    TransactionInfo = {}
    for key in key_TransactionInfo:
        ic_key = key
        if ic_key == 'typeRefNo':
            ic_key = "invoice_number"
        if ic_key in ic2d:
            value = ic2d.get(ic_key)
            TransactionInfo[key] = filter_date(value)

    if len(TransactionInfo) > 0:
        output['transactionInfo'] = TransactionInfo

    key_itemSummary = ['totalAmount', 'taxPercent', 'taxAmount', 'shippingCharges',
                       'handlingCharges']
    itemSummary = {}
    for key in key_itemSummary:
        ic_key = key
        if ic_key == 'totalAmount':
            ic_key = "amount"
        if ic_key in ic2d:
            value = filter_date(ic2d.get(ic_key))
            try:
                itemSummary[key] = float(value)
            except:
                itemSummary[key] = value

    if len(itemSummary) > 0:
        output['itemSummary'] = itemSummary

    key_paymentSummary = ['paymentType', 'netAmount', 'reference', 'authorizationCode', 'status']
    paymentSummary = {}
    for key in key_paymentSummary:
        ic_key = key
        # if ic_key == 'netAmount':
        #     ic_key = "amount"
        if ic_key in ic2d:
            value = filter_date(ic2d.get(ic_key))
            try:
                if "netAmount" == ic_key:
                    value = re.sub(",", "", value)
                paymentSummary[key] = float(value)
            except:
                paymentSummary[key] = value

    if "netAmount" not in paymentSummary:
        value = filter_date(ic2d.get("amount"))
        try:
            paymentSummary["netAmount"] = float(value)
        except:
            paymentSummary["netAmount"] = value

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

    if output['transactionInfo']['typeRefNo'] == "na":
        if len(str(output).split("quote")) > 1:
            raise Exception("quote: double quote with missing closing one")

    return output
