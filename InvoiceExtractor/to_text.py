import os
import re
import subprocess
import unicodedata
from functools import cmp_to_key

import numpy as np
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

    subpro = subprocess.Popen(['pdftohtml', '-xml', "-fontfullname", "-nodrm", "-i", inputfile],
                              stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT)
    stdout, stderr = subpro.communicate()
    map_id_font = {}
    with open(inputfile.replace(".pdf", '.xml'), "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        for p in soup.find_all('page'):
            height = float(p.get('height'))
            width = float(p.get('width'))
            number = int(p.get('number')) - 1
            try:
                _, _, ptw, pth = pdf.pages[number].MediaBox
                ptw, pth = float(ptw), float(pth)
            except:
                ptw, pth = 850, 650

            for f in p.find_all('fontspec'):
                r = [f.get('color'), f.get('family'), f.get('size')]
                id = f.get('id')
                map_id_font[id] = r
            r = []
            for line in p.find_all('text'):
                ori_text = line.text
                text = str(ori_text).rstrip()
                w_ratio = 1.0 * len(text) / len(ori_text)

                xmin = float(line.get('left')) * ptw / width
                ymin = float(line.get('top')) * pth / height
                h = float(line.get('height')) * pth / height
                w = w_ratio * float(line.get('width')) * ptw / width
                xmax = xmin + w
                ymax = ymin + h

                font = map_id_font[line.get('font')]
                loc = [xmin, pth - ymax, xmax, pth - ymin]
                r.append([",".join([str(l) for l in loc]), text] + font[:2])
            pages.append(r)
            page_size.append([ptw, pth])
    os.remove(inputfile.replace(".pdf", '.xml'))
    return pages, page_size


def tesseract_converter(inputfile, is_topdf=False):
    pages = []
    page_size = []
    cmd_args = []
    lang = 'eng'
    tesseract_cmd = "tesseract"
    if is_topdf:
        extension = "pdf"
        outputfile = "pdf_tmp"
    else:
        extension = "alto"
        outputfile = "tmp"
    cmd_args += (tesseract_cmd, "--oem","3", "--dpi", "300", inputfile, outputfile)
    cmd_args += ('-l', lang)
    cmd_args.append(extension)

    subpro = subprocess.Popen(cmd_args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    stdout, stderr = subpro.communicate()
    if is_topdf:
        return outputfile+".pdf"
    with open(outputfile+".xml", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        for p in soup.find_all('page'):
            height = float(p.get('height'))
            width = float(p.get('width'))

            ptw, pth = 792, 612
            r = []
            for textline in p.find_all('textline'):
                merge = ""
                is_start = True
                is_done = False
                xmin = None
                ymin = None
                xmax = None
                ymax = None
                for line in textline.find_all('string'):
                    ori_text = line.get("content")
                    text = str(ori_text).rstrip()
                    w_ratio = 1.0 * len(text) / len(ori_text)

                    _xmin = float(line.get('hpos')) * ptw / width
                    _ymin = float(line.get('vpos')) * pth / height
                    h = float(line.get('height')) * pth / height
                    w = w_ratio * float(line.get('width')) * ptw / width
                    _xmax = _xmin + w
                    _ymax = _ymin + h
                    is_done = False
                    font = ["XXXX", "YYYY"]
                    if is_start:
                        is_start = False
                        xmin = _xmin
                        ymin = _ymin
                    elif _xmax - xmax >= 60:
                        # break
                        loc = [xmin, pth - ymax, xmax, pth - ymin]
                        r.append([",".join([str(l) for l in loc]), merge] + font)
                        xmin = _xmin
                        ymin = _ymin
                        merge = ""
                        is_done = True
                    merge = (merge + " " + text).strip()
                    xmax = _xmax
                    ymax = _ymax
                if not is_done \
                        and xmin is not None \
                        and ymin is not None \
                        and xmax is not None \
                        and ymax is not None:
                    loc = [xmin, pth - ymax, xmax, pth - ymin]
                    r.append([",".join([str(l) for l in loc]), merge] + font)
            pages.append(r)
            page_size.append([ptw, pth])
    os.remove(outputfile+".xml")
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


def cv2json(inputfile, is_image=False):
    if is_image:
        pages, p_size = tesseract_converter(inputfile)
    else:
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


def __cmp_func(a, b):
    x_a, y_a = a[1], a[0]
    x_b, y_b = b[1], b[0]
    x_jitter = 10
    y_jitter = 10
    if abs(x_a - x_b) < x_jitter:
        x_a = x_b

    if abs(y_a - y_b) < y_jitter:
        y_a = y_b

    a, b = (y_a, x_a), (y_b, x_b)
    if a < b:
        return -1
    elif a > b:
        return 1
    else:
        return 0


def grouper(iterable, texts, interval=2):
    prev = None
    group = []
    charactors = "a-z0-9A-Z_ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠàáâãèéêìíòóôõùúăđĩũơƯĂẠẢẤẦẨẪẬẮẰẲẴẶẸẺẼỀỀỂưăạảấầẩẫậắằẳẵặẹẻẽềềểỄỆỈỊỌỎỐỒỔỖỘỚỜỞỠỢỤỦỨỪễệỉịọỏốồổỗộớờởỡợụủứừỬỮỰỲỴÝỶỸửữựỳỵỷỹ"
    for item in iterable:

        if not prev or (abs(item[0][0] - prev[0][0]) <= interval
                        and (item[0][1] - prev[0][-1]) < 100 and re.match(
                    r"^[\s%s:]+.*" % charactors, texts[item[1]])):
            group.append(item)
        else:
            yield group
            group = [item]
        prev = item
    if group:
        yield group


def join_text(tag, is_sorted=False):
    texts, bboxes, cons = list(zip(*tag))
    bboxes = list(zip(bboxes, range(len(bboxes))))
    heights = list()
    for bbox in bboxes:
        y1, x1, y2, x2 = bbox[0]
        heights.append(1.0 * (y2 - y1))
    median_height = np.mean(heights) / 2  # Find half of the median height
    bboxes_list = sorted(bboxes, key=lambda k: cmp_to_key(__cmp_func)(
        k[0]))  # Sort the bounding boxes based on y1 coordinate ( y of the left-top coordinate )
    combined_bboxes = grouper(bboxes_list, texts, median_height)  # Group the bounding boxes
    outputs = []
    for group in combined_bboxes:
        # group = sorted(group, key=lambda k: k[0][1])
        unzip_group, _ = list(zip(*group))
        x_min = min(unzip_group, key=lambda k: k[0])[0]  # Find min of x1
        x_max = max(unzip_group, key=lambda k: k[2])[2]  # Find max of x2
        y_min = min(unzip_group, key=lambda k: k[1])[1]  # Find min of y1
        y_max = max(unzip_group, key=lambda k: k[3])[3]  # Find max of y2
        l_con = []
        l_text = []
        for i in range(len(group)):
            index = group[i][1]
            l_con.append(cons[index])
            l_text.append(texts[index])
        outputs.append([" ".join(l_text), [y_min, x_min, y_max, x_max], np.mean(l_con)])
    if is_sorted:
        return sorted(outputs, key=lambda k: cmp_to_key(__cmp_func)(k[1]))
    else:
        return outputs