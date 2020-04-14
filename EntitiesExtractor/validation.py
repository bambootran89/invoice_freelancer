import re
import unicodedata
from datetime import datetime
from dateutil.parser import parse


def date_parsing(ori_value, end=None, get_text=False):
    # hard rule, will be replaced
    if "7 8 and 10".lower() in re.sub("\s+", " ", ori_value).lower():
        return []
    count = 0
    accept_failed_count = 0
    for d in re.sub("\s+"," ",ori_value).split(" "):
        match = re.match(r'.*([1-3][0-9]{3})', d)
        if match is not None:
            count+=1
        else:
            accept_failed_count+=1

    if count>=3 and accept_failed_count<1:
        return []

    if len(ori_value) > 50:
        return []

    # end_date = ""
    # start_date = ""
    # left_end = ""
    # left_start = ""

    def __get_date(__value):
        __end_date = ""
        __start_date = ""
        __left_start = ""
        __left_end = ""
        for i in range(len(__value)):
            v = " ".join(__value[i:])
            try:
                __end_date = parse(v, fuzzy_with_tokens=True)

                __left_end = __end_date[-1][-1]
                break
            except:
                pass
        for i in range(1, len(__value) + 1)[::-1]:
            v = " ".join(__value[:i])
            try:
                __start_date = parse(v, fuzzy_with_tokens=True)

                __left_start = __start_date[-1][0]
                break
            except:
                pass
        return __end_date, __start_date, __left_end, __left_start

    value = unicodedata.normalize("NFD", " %s " % ori_value).split(" ")
    end_date, start_date, left_end, left_start = __get_date(value)

    if left_start == "" and left_end == "":
        value = unicodedata.normalize("NFD", " %s " % ori_value)
        value = re.sub("-", " ", value)
        value = value.split(" ")
        end_date, start_date, left_end, left_start = __get_date(value)

    if get_text:
        return "%s %s" % (left_start, left_end) if left_start != "" or left_end != "" else " ".join(
            value)

    if isinstance(start_date, tuple):
        start_date = start_date[0].strftime("%d/%m/%Y")
    if isinstance(end_date, tuple):
        end_date = end_date[0].strftime("%d/%m/%Y")

    value_low = unicodedata.normalize("NFD", " ".join(value).lower())
    if len(re.findall('present|now|hiện tại|nay|current|ongoing', value_low)) > 0:
        if end_date == start_date and start_date != "":
            if end is None:
                end_date = datetime.now().strftime("%d/%m/%Y")
            else:
                end_date = end.strftime("%d/%m/%Y")

    if start_date == end_date:
        end_date = ""

    if start_date != "":
        if end_date == "":

            return [start_date]
        else:
            return ["%s-%s" % (start_date, end_date)]

    else:
        return []


if __name__ == '__main__':
    print(date_parsing("7 8 10", get_text=False))
