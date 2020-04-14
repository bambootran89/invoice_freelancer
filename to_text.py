import os
import re
import subprocess
import unicodedata

from bs4 import BeautifulSoup
from pdfrw import PdfReader


def pdftohtml_converter(inputfile):
    pages = []
    page_size = []
    try:
        pdf = PdfReader(inputfile)
    except Exception as e:
        pdf = None
        print(e)

    subpro = subprocess.Popen(['pdftohtml', '-xml', "-fontfullname", "-i", inputfile],
                              stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT)
    stdout, stderr = subpro.communicate()
    map_id_font = {}
    with open(inputfile.replace(".pdf", '.xml'), "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read())
        for p in soup.find_all('page'):
            height = float(p.get('height'))
            width = float(p.get('width'))
            number = int(p.get('number')) - 1
            _, _, ptw, pth = pdf.pages[number].MediaBox
            ptw, pth = float(ptw), float(pth)
            for f in p.find_all('fontspec'):
                r = [f.get('color'), f.get('family'), f.get('size')]
                id = f.get('id')
                map_id_font[id] = r
            r = []
            for line in p.find_all('text'):
                xmin = float(line.get('left')) * ptw / width
                ymin = float(line.get('top')) * pth / height
                h = float(line.get('height')) * pth / height
                w = float(line.get('width')) * ptw / width
                xmax = xmin + w
                ymax = ymin + h
                text = line.text
                font = map_id_font[line.get('font')]
                loc = [xmin, pth - ymax, xmax, pth - ymin]
                r.append([",".join([str(l) for l in loc]), text] + font[:2])
            pages.append(r)
            page_size.append([ptw, pth])
    os.remove(inputfile.replace(".pdf", '.xml'))
    return pages, page_size


def get_textline(a_l, page_size, pass_result={}, offset=0, count=0, drop_threshold=2):
    off = 0
    result = {}
    normal_x = 650
    normal_y = 850
    OFFSET_SIZE = 17

    def per_page(a_l_inside):
        nonlocal count, result, off
        for a in a_l_inside:
            value = re.sub(" +", " ", a[1].strip())
            value = unicodedata.normalize("NFD", value)

            # normalizing text
            if len(value[1::2].strip()) == 0:
                value = value[0::2]
            if len(value) < drop_threshold:
                continue

            x1, y1, x2, y2 = [float(n) for n in a[0].split(",")]
            if y1 == y2:
                y2 += OFFSET_SIZE

            if page_size:
                x_ratio = 1.0 * float(page_size[0]) / normal_x
                y_ratio = 1.0 * float(page_size[1]) / normal_y
                # print("from: ", x1, y1, x2, y2)
                x1, x2 = int(x1 / x_ratio), int(x2 / x_ratio)
                y1, y2 = int(y1 / y_ratio), int(y2 / y_ratio)

            # print("to: ", x1, y1, x2, y2)
            loc = [normal_y - y2 + offset, x1, normal_y - y1 + offset, x2]

            off = max([(normal_y - y2 + offset), off])

            result["text_line%d" % count] = {"value": value, "location": loc}
            count += 1

    per_page(a_l)

    pass_result.update(result)
    return pass_result, off, count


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


def cv2json(inputfile):
    pages, p_size = pdftohtml_converter(inputfile)

    output = {}
    page_size = {}
    for i in range(len(pages)):
        output["page_%d" % i] = pages[i]
        page_size["page_%d" % i] = p_size[i]

    offset = 0
    count = 0
    result = {}
    for p in output:
        result, offset, count = get_textline(output[p], page_size[p], result, offset, count)

    result['name'] = inputfile.replace(".pdf", '.json').split("/")[-1]
    if len(result) <= 1:
        return {"type": 1, "name": "can not parse your cv"}, result
    else:
        return {"type": -1, "name": "uploading to deep model"}, result
