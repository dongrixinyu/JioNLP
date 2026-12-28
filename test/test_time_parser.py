# -*- coding=utf-8 -*-
"""测试时间解析工具 jio.parse_time

按时间表达类型拆分为独立测试类，每条数据通过 pytest.mark.parametrize 独立执行与报告。
未支持/待调研表达已归档至 test/time_parser_todo.txt。
"""

import datetime

import pytest

import jionlp as jio

TS_1 = 1623604000  # 2021-06-14 01:06:40
TS_2 = 1630480532  # 2021-09-01 15:15:32


def _format_base(time_base):
    if time_base == TS_1:
        return 'TS_1'
    if time_base == TS_2:
        return 'TS_2'
    if isinstance(time_base, list):
        return '-'.join(str(x) for x in time_base[:3])
    if isinstance(time_base, dict):
        return ','.join(f'{k}={v}' for k, v in time_base.items())
    return str(time_base)


def _make_ids(cases):
    """生成可读且唯一的用例 ID；同文本不同基准时间时自动附带基准标识。"""
    counts = {}
    for case in cases:
        counts[case[0]] = counts.get(case[0], 0) + 1
    ids = []
    for case in cases:
        text = case[0]
        if counts[text] > 1:
            ids.append(f'{text}|{_format_base(case[1])}')
        else:
            ids.append(text)
    return ids


def _assert_parse_time(text, time_base, expected, **kwargs):
    tb = list(time_base) if isinstance(time_base, list) else time_base
    actual = jio.parse_time(text, time_base=tb, **kwargs)
    assert actual == expected, (
        f'\n输入: {text!r}\ntime_base={time_base!r}, kwargs={kwargs!r}'
    )


NUMERIC_CASES = [
    ('20240307', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2024-03-07 00:00:00', '2024-03-07 23:59:59']}),
    ('2022 11 23', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-11-23 00:00:00', '2022-11-23 23:59:59']}),
    ('2019/04/19', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-04-19 00:00:00', '2019-04-19 23:59:59']}),
    ('2018-11-29 18:59', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2018-11-29 18:59:00', '2018-11-29 18:59:59']}),
    ('2019-05-27 09:36:46', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-05-27 09:36:46', '2019-05-27 09:36:46']}),
    ('2018-12-1209:03', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2018-12-12 09:03:00', '2018-12-12 09:03:59']}),
    ('2019.9.6', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-09-06 00:00:00', '2019-09-06 23:59:59']}),
    ('1994.01-19', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1994-01-19 00:00:00', '1994-01-19 23:59:59']}),
    ('1999.08-2002.02', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['1999-08-01 00:00:00', '2002-02-28 23:59:59']}),
    ('2008.03-2009', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2008-03-01 00:00:00', '2009-12-31 23:59:59']}),
    ('2019.05.29 15:20-2020.01.12 12:10', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-05-29 15:20:00', '2020-01-12 12:10:59']}),
    ('6·30', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-30 00:00:00', '2021-06-30 23:59:59']}),
    ('2018', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2018-01-01 00:00:00', '2018-12-31 23:59:59']}),
    ('2021-09-0910:09', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-09 10:09:00', '2021-09-09 10:09:59']}),
    ('2021-09-12-11：23', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-12 11:23:00', '2021-09-12 11:23:59']}),
    ('09-01 20:01', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-01 20:01:00', '2021-09-01 20:01:59']}),
    ('09-01 20:01 至 12-01 18:07', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-09-01 20:01:00', '2021-12-01 18:07:59']}),
    ('09-01', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-01 00:00:00', '2021-09-01 23:59:59']}),
]


STANDARD_YMD_CASES = [
    ('2015年8月12日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2015-08-12 00:00:00', '2015-08-12 23:59:59']}),
    ('15年3月2日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2015-03-02 00:00:00', '2015-03-02 23:59:59']}),
    ('03年2月28日', datetime.datetime(2021, 5, 6),
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2003-02-28 00:00:00', '2003-02-28 23:59:59']}),
    ('9月30日', [2008, 3, 13],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2008-09-30 00:00:00', '2008-09-30 23:59:59']}),
    ('98年4月', [1997, 7, 1, 12, 30, 0],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1998-04-01 00:00:00', '1998-04-30 23:59:59']}),
    ('12月30号', {'year': 1837},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1837-12-30 00:00:00', '1837-12-30 23:59:59']}),
    ('零七年八月二十九号', 1509329124.,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2007-08-29 00:00:00', '2007-08-29 23:59:59']}),
    ('九零年9月十号', 109329124.,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1990-09-10 00:00:00', '1990-09-10 23:59:59']}),
    ('十二月20号', 109329124.,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1973-12-20 00:00:00', '1973-12-20 23:59:59']}),
    ('二零零三年十二月', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2003-12-01 00:00:00', '2003-12-31 23:59:59']}),
    ('二〇〇六年十二月', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2006-12-01 00:00:00', '2006-12-31 23:59:59']}),
    ('二○○六年十二月', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2006-12-01 00:00:00', '2006-12-31 23:59:59']}),
    ('二○二六年三月十四日', 109329124.,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2026-03-14 00:00:00', '2026-03-14 23:59:59']}),
    ('2023年', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2023-01-01 00:00:00', '2023-12-31 23:59:59']}),
    ('三三年', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1933-01-01 00:00:00', '1933-12-31 23:59:59']}),
    ('91年5月', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1991-05-01 00:00:00', '1991-05-31 23:59:59']}),
    ('2020年3月左右', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2020-03-01 00:00:00', '2020-03-31 23:59:59']}),
]


QUARTER_CASES = [
    ('07年第三季度', [2008, 3, 2, 0],
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2007-07-01 00:00:00', '2007-09-30 23:59:59']}),
    ('2021年前两个季度', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-01 00:00:00', '2021-06-30 23:59:59']}),
    ('2022年首季度', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2022-01-01 00:00:00', '2022-03-31 23:59:59']}),
    ('九七年一季度', [1999, 9, 2],
        {'type': 'time_span', 'definition': 'accurate', 'time': ['1997-01-01 00:00:00', '1997-03-31 23:59:59']}),
    ('一季度', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-01 00:00:00', '2021-03-31 23:59:59']}),
    ("1季度中国经营状况", TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-01 00:00:00', '2021-03-31 23:59:59']}),
    ('Q1季度', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-01 00:00:00', '2021-03-31 23:59:59']}),
    ('今年前三季度', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-01 00:00:00', '2021-09-30 23:59:59']}),
    ('上个季度', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-01 00:00:00', '2021-03-31 23:59:59']}),
    ('2013年一季度末', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2013-03-01 00:00:00', '2013-03-31 23:59:59']}),
    ('去年四季度初', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-10-01 00:00:00', '2020-10-31 23:59:59']}),
    ('上季度末', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-03-01 00:00:00', '2021-03-31 23:59:59']}),
    ('本季度', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-04-01 00:00:00', '2021-06-30 23:59:59']}),
]


CENTURY_DECADE_CASES = [
    ('18世纪', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['1700-01-01 00:00:00', '1799-12-31 23:59:59']}),
    ('上世纪80年代', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['1980-01-01 00:00:00', '1989-12-31 23:59:59']}),
    ('十九世纪七十年代', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['1870-01-01 00:00:00', '1879-12-31 23:59:59']}),
    ('二十世纪九十年代末期', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['1997-01-01 00:00:00', '1999-12-31 23:59:59']}),
    ('11世纪初', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['1000-01-01 00:00:00', '1019-12-31 23:59:59']}),
    ('20世纪60年代前期', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['1960-01-01 00:00:00', '1962-12-31 23:59:59']}),
]


MONTH_RANGE_IN_YEAR_CASES = [
    ('2022年前十一个月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2022-01-01 00:00:00', '2022-11-30 23:59:59']}),
    ('70年第8个月', [1965, 10, 1, 12, 30, 0],
        {'type': 'time_span', 'definition': 'accurate', 'time': ['1970-08-01 00:00:00', '1970-08-31 23:59:59']}),
    ('2005年首月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2005-01-01 00:00:00', '2005-01-31 23:59:59']}),
    ('五八年前七个月', 10,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['1958-01-01 00:00:00', '1958-07-31 23:59:59']}),
    ('二零二一年后三月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-10-01 00:00:00', '2021-12-31 23:59:59']}),
    ('1967年前两月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['1967-01-01 00:00:00', '1967-02-28 23:59:59']}),
    ('今年前五个月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-01 00:00:00', '2021-05-31 23:59:59']}),
]


FUZZY_MONTH_CASES = [
    ('19年底', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2019-11-01 00:00:00', '2019-12-31 23:59:59']}),
    ('1993年上半年', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['1993-01-01 00:00:00', '1993-06-30 23:59:59']}),
    ('二零二二年伊始', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2022-01-01 00:00:00', '2022-01-31 23:59:59']}),
    ('明年初', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2022-01-01 00:00:00', '2022-02-28 23:59:59']}),
    ('明年年初', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2022-01-01 00:00:00', '2022-02-28 23:59:59']}),
    ('次年年末', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2022-11-01 00:00:00', '2022-12-31 23:59:59']}),
    ('去年暑假', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2020-07-01 00:00:00', '2020-08-31 23:59:59']}),
    ('年底', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-11-01 00:00:00', '2021-12-31 23:59:59']}),
    ('年底前', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 01:06:40', '2021-12-31 23:59:59']}),
]


RELATIVE_YMD_CASES = [
    ('同月9号17点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-09 17:00:00', '2021-06-09 17:59:59']}),
    ('上个月15号', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-05-15 00:00:00', '2021-05-15 23:59:59']}),
    ('下月九号', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-07-09 00:00:00', '2021-07-09 23:59:59']}),
    ('本月9日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-09 00:00:00', '2021-06-09 23:59:59']}),
    ('上一个月', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-05-01 00:00:00', '2021-05-31 23:59:59']}),
    ('这个月前两天', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-01 00:00:00', '2021-06-02 23:59:59']}),
    ('上月最后五天', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-05-27 00:00:00', '2021-05-31 23:59:59']}),
    ('1月3', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-01-03 00:00:00', '2021-01-03 23:59:59']}),
    ('十月31', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-10-31 00:00:00', '2021-10-31 23:59:59']}),
    ("4月前4天", TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-04-01 00:00:00', '2021-04-04 23:59:59']}),
    ('本月初', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-01 00:00:00', '2021-06-05 23:59:59']}),
    ('当月', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-01 00:00:00', '2021-06-30 23:59:59']}),
    ('去年3月3号', {'year': 1966},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1965-03-03 00:00:00', '1965-03-03 23:59:59']}),
    ('今年六月', {'year': 1966},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['1966-06-01 00:00:00', '1966-06-30 23:59:59']}),
    ('明年3月份', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2022-03-01 00:00:00', '2022-03-31 23:59:59']}),
    ('上一年', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-01-01 00:00:00', '2020-12-31 23:59:59']}),
    ('这一年', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-01 00:00:00', '2021-12-31 23:59:59']}),
    ('现在', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2021-06-14 01:06:40']}),
    ('前两天', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-07 00:00:00', '2021-06-12 23:59:59']}),
    ('前两年', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2016-01-01 00:00:00', '2019-12-31 23:59:59']}),
    ('前两个钟头', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-13 19:00:00', '2021-06-13 23:59:59']}),
    ('前两分钟', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 00:57:00', '2021-06-14 01:04:59']}),
    ('大后天上午10点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-17 10:00:00', '2021-06-17 10:59:59']}),
    ('前天', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-08-30 00:00:00', '2021-08-30 23:59:59']}),
    ('后天', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-16 00:00:00', '2021-06-16 23:59:59']}),
    ('今天', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 00:00:00', '2021-06-14 23:59:59']}),
    ('大大后天', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-18 00:00:00', '2021-06-18 23:59:59']}),
    ('昨晚8时35分', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-13 20:35:00', '2021-06-13 20:35:59']}),
    ('当晚十时', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 22:00:00', '2021-06-14 22:59:59']}),
    ('今天十一点半', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 11:30:00', '2021-06-14 11:30:59']}),
    ('本日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 00:00:00', '2021-06-14 23:59:59']}),
]


FUZZY_MODIFIER_CASES = [
    ('前年9月2号左右', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2019-09-02 00:00:00', '2019-09-02 23:59:59']}),
    ('晚上8点许', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-14 20:00:00', '2021-06-14 20:59:59']}),
    ('八月二十八号早上8点11分许', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-08-28 08:11:00', '2021-08-28 08:11:59']}),
    ('3年后', {'year': 2021},
        {'type': 'time_span', 'definition': 'blur', 'time': ['2024-01-01 00:00:00', '2024-12-31 23:59:59']}),
    ('两年前', {'year': 2021},
        {'type': 'time_span', 'definition': 'blur', 'time': ['2019-01-01 00:00:00', '2019-12-31 23:59:59']}),
    ('一年半以前', {'year': 2021},
        {'type': 'time_span', 'definition': 'blur', 'time': ['-inf', '2019-07-31 23:59:59']}),
    ('一年半以前', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['-inf', '2019-12-31 23:59:59']}),
    ('半年之后', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['2021-12-01 00:00:00', 'inf']}),
    ('二十几年前', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['1991-01-01 00:00:00', '2001-12-31 23:59:59']}),
    ('1000多年之后', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['3020-01-01 00:00:00', 'inf']}),
    ('几十年之后', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2041-01-01 00:00:00', '2121-12-31 23:59:59']}),
    ('一刻钟后', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 01:21:40', '2021-06-14 01:36:40']}),
    ('6月上旬', {'year': 2021},
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-01 00:00:00', '2021-06-10 23:59:59']}),
    ('1999年7月下旬', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['1999-07-21 00:00:00', '1999-07-31 23:59:59']}),
    ('九月下旬', {'year': 2021},
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-09-21 00:00:00', '2021-09-30 23:59:59']}),
    ('8月初前', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 01:06:40', '2021-08-05 23:59:59']}),
    ('2018年10月底', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2018-10-25 00:00:00', '2018-10-31 23:59:59']}),
    ('十二月月底', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-12-25 00:00:00', '2021-12-31 23:59:59']}),
    ('去年6月上旬', {'year': 2021},
        {'type': 'time_span', 'definition': 'blur', 'time': ['2020-06-01 00:00:00', '2020-06-10 23:59:59']}),
]


NTH_WEEK_OF_MONTH_CASES = [
    ('本月第2周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 00:00:00', '2021-06-20 23:59:59']}),
    ('当月第三周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-21 00:00:00', '2021-06-27 23:59:59']}),
    ('下月第四周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-07-26 00:00:00', '2021-08-01 23:59:59']}),
    ('上月第一周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-05-03 00:00:00', '2021-05-09 23:59:59']}),
    ('2月份第二周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-02-08 00:00:00', '2021-02-14 23:59:59']}),
    ('3月第三周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-03-15 00:00:00', '2021-03-21 23:59:59']}),
    ('四月第4周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-04-26 00:00:00', '2021-05-02 23:59:59']}),
    ('五月第一周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-05-03 00:00:00', '2021-05-09 23:59:59']}),
    ('2023年三月的第二周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2023-03-13 00:00:00', '2023-03-19 23:59:59']}),
    ('二零二零年五月第一周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-05-04 00:00:00', '2020-05-10 23:59:59']}),
    ('去年十二月第一周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-12-07 00:00:00', '2020-12-13 23:59:59']}),
    ('今年三月第三周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-03-15 00:00:00', '2021-03-21 23:59:59']}),
    ('明年七月第2周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2022-07-11 00:00:00', '2022-07-17 23:59:59']}),
]


WEEKDAY_AND_YEAR_WEEK_CASES = [
    ('上周', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-07 00:00:00', '2021-06-13 23:59:59']}),
    ('这周', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-14 00:00:00', '2021-06-20 23:59:59']}),
    ('上上周', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-05-31 00:00:00', '2021-06-06 23:59:59']}),
    ('下周六', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-26 00:00:00', '2021-06-26 23:59:59']}),
    ('下周周六', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-26 00:00:00', '2021-06-26 23:59:59']}),
    ('前两周', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-05-31 00:00:00', '2021-06-14 01:06:40']}),
    ('4个星期之后', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-07-12 00:00:00', '2021-07-18 23:59:59']}),
    ('星期天', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-20 00:00:00', '2021-06-20 23:59:59']}),
    ('下个星期一', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-21 00:00:00', '2021-06-21 23:59:59']}),
    ('6月第3个星期日', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-20 00:00:00', '2021-06-20 23:59:59']}),
    ('八月份的第一个周二', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-08-03 00:00:00', '2021-08-03 23:59:59']}),
    ('周二早上', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-15 06:00:00', '2021-06-15 09:59:59']}),
    ('6月1日周六早上10点钟', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-01 10:00:00', '2021-06-01 10:59:59']}),
    ('上个礼拜天', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-13 00:00:00', '2021-06-13 23:59:59']}),
    ('20年第52周', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-12-28 00:00:00', '2021-01-03 23:59:59']}),
    ('21年第一个礼拜', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-04 00:00:00', '2021-01-10 23:59:59']}),
    ('今年第三十七个星期', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-09-13 00:00:00', '2021-09-19 23:59:59']}),
]


YMD_HMS_CASES = [
    ('7月4日晚上7点09分18秒', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-07-04 19:09:18', '2021-07-04 19:09:18']}),
    ('去年7月4日晚上7点09分', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-07-04 19:09:00', '2020-07-04 19:09:59']}),
    ('早上7点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 07:00:00', '2021-06-14 07:59:59']}),
    ('9日上午', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-09 07:00:00', '2021-06-09 11:59:59']}),
    ('下月15号下午6点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-07-15 18:00:00', '2021-07-15 18:59:59']}),
    ('下月15号下午6点前', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2021-07-15 18:59:59']}),
    ('农历8月十五晚8点', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-21 20:00:00', '2021-09-21 20:59:59']}),
    ('上周六中午12点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-12 12:00:00', '2021-06-12 12:59:59']}),
    ('大前年七夕节半夜11点', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2018-08-17 23:00:00', '2018-08-17 23:59:59']}),
    ('大前年七夕节半夜1点', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2018-08-17 01:00:00', '2018-08-17 01:59:59']}),
    ('下个月9号早上8点到中午12点', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-07-09 08:00:00', '2021-07-09 12:00:00']}),
    ('昨天9点20', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-13 09:20:00', '2021-06-13 09:20:59']}),
    ('上个月23号晚上九点零九', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-05-23 21:09:00', '2021-05-23 21:09:59']}),
    ('12月9日零时至12月16日24时', {'year': 2021},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-12-09 00:00:00', '2021-12-17 00:00:00']}),
    ('13:20~次日05:40', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 13:20:00', '2021-06-15 05:40:59']}),
    ('夜里12点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-15 00:00:00', '2021-06-15 00:59:59']}),
    ('下午5点多钟', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 17:00:00', '2021-06-14 17:59:59']}),
    ('十一点半', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 11:30:00', '2021-06-14 11:30:59']}),
    ('晚上十一点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 23:00:00', '2021-06-14 23:59:59']}),
    ('晚上十一点钟', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 23:00:00', '2021-06-14 23:59:59']}),
    ('晚上十一点整', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 23:00:00', '2021-06-14 23:59:59']}),
    ('是一个十一点的事', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 11:00:00', '2021-06-14 11:59:59']}),
    ('你十一点过去了是不是？', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 11:00:00', '2021-06-14 11:59:59']}),
]


COLON_AND_SUBHOUR_CLOCK_CASES = [
    ('上月30号12:37', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-05-30 12:37:00', '2021-05-30 12:37:59']}),
    ('35:37', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 01:35:37', '2021-06-14 01:35:37']}),
    ('15:37', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 15:37:00', '2021-06-14 15:37:59']}),
    ('2019年6月28日下午3:00', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-06-28 15:00:00', '2019-06-28 15:00:59']}),
    ('2019年6月28日9:30~11:30', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-06-28 09:30:00', '2019-06-28 11:30:59']}),
    ('大前天晚上9~11点', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-11 21:00:00', '2021-06-11 23:00:00']}),
    ('晚上5点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 17:00:00', '2021-06-14 17:59:59']}),
    ('10：13', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 10:13:00', '2021-06-14 10:13:59']}),
    ('下午6:42:02', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 18:42:02', '2021-06-14 18:42:02']}),
    ('明天下午七八点', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-15 19:00:00', '2021-06-15 20:59:59']}),
    ('4月26日20时1刻', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-04-26 20:15:00', '2021-04-26 20:15:59']}),
    ('去年十一月廿九下午4点半', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-01-12 16:30:00', '2021-01-12 16:30:59']}),
    ('9日0时至18时三刻', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-09 00:00:00', '2021-06-09 18:45:59']}),
    ('上午9:00～11:30', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 09:00:00', '2021-06-14 11:30:59']}),
]


FUZZY_CLOCK_CASES = [
    ('夜间至次日上午', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 20:00:00', '2021-06-15 11:59:59']}),
    ('当日午夜', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-14 00:00:00', '2021-06-14 00:59:59']}),
    ('白天', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-14 06:00:00', '2021-06-14 18:59:59']}),
    ('午后', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-14 13:00:00', '2021-06-14 14:59:59']}),
    ('昨天黎明', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-13 04:00:00', '2021-06-13 06:59:59']}),
    ('前天后半夜', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-12 02:00:00', '2021-06-12 04:59:59']}),
]


FROM_TO_SPAN_CASES = [
    ('2017年8月11日至8月22日', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2017-08-11 00:00:00', '2017-08-22 23:59:59']}),
    ('2017年8月15日至2018年3月29日', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2017-08-15 00:00:00', '2018-03-29 23:59:59']}),
    ('2017年8月至11月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2017-08-01 00:00:00', '2017-11-30 23:59:59']}),
    ('2017年五月至2018年四月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2017-05-01 00:00:00', '2018-04-30 23:59:59']}),
    ('二〇一九年5月8日起', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-05-08 00:00:00', '2021-06-14 01:06:40']}),
    ('从去年9月起', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-09-01 00:00:00', '2021-06-14 01:06:40']}),
    ('从2001年起至今', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2001-01-01 00:00:00', '2021-06-14 01:06:40']}),
    ('从2008年——2018年', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2008-01-01 00:00:00', '2018-12-31 23:59:59']}),
    ('从2015年1月至12月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2015-01-01 00:00:00', '2015-12-31 23:59:59']}),
    ('从2018年12月九号到十五号', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2018-12-09 00:00:00', '2018-12-15 23:59:59']}),
    ('2019年感恩节到2021年母亲节', {'year': 2020},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-11-28 00:00:00', '2021-05-09 23:59:59']}),
    ('去年春节到元宵节', {'year': 2020},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-02-05 00:00:00', '2019-02-19 23:59:59']}),
    ('11/3号早上', TS_1,  # 只强调了 月、日，未强调年，此时可能存在一些异常。
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-11-03 06:00:00', '2021-11-03 09:59:59']}),
    ('明年6月之前', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2022-06-30 23:59:59']}),
    ('1985到89年9月', {'year': 2020},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['1985-01-01 00:00:00', '1989-09-30 23:59:59']}),
    ('2019年4月12-19日', {'year': 2020},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-04-12 00:00:00', '2019-04-19 23:59:59']}),
    ('9~12点半', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 09:00:00', '2021-06-14 12:30:59']}),
    ('2019年1-五月', {'year': 2020},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-01-01 00:00:00', '2019-05-31 23:59:59']}),
    ('2018年1－9月份', {'year': 2020},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2018-01-01 00:00:00', '2018-09-30 23:59:59']}),
    ('2020至2025年前', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-01-01 00:00:00', '2025-12-31 23:59:59']}),
    ('从上个月到今天', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-05-01 00:00:00', '2021-06-14 01:06:40']}),
    ('明天下午3点至下午8点', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-15 15:00:00', '2021-06-15 20:00:00']}),
    ('上周星期三到这周二', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-09 00:00:00', '2021-06-15 23:59:59']}),
    ('去年到现在', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-01-01 00:00:00', '2021-06-14 01:06:40']}),
    ('2021年4月20日11:00时至2021年4月25日17:00时', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-04-20 11:00:00', '2021-04-25 17:00:59']}),
    ('自2020-05-26至2020-05-29止', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-05-26 00:00:00', '2020-05-29 23:59:59']}),
    ('从2020-05-26至2020-05-29止', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-05-26 00:00:00', '2020-05-29 23:59:59']}),
    ('自2020-05-26起至2020-05-29止', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2020-05-26 00:00:00', '2020-05-29 23:59:59']}),
    ('2018年2——4月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2018-02-01 00:00:00', '2018-04-30 23:59:59']}),
    ('明年底前', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 01:06:40', '2022-12-31 23:59:59']}),
    ('明年初之前', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 01:06:40', '2022-02-28 23:59:59']}),
    ('2025年前', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2025-12-31 23:59:59']}),
    ('二零四九年十月一号以前', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2049-10-01 23:59:59']}),
    ('三年前', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2018-01-01 00:00:00', '2018-12-31 23:59:59']}),
    ('二〇三五年前', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2035-12-31 23:59:59']}),
    ('今晚八点以后', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 20:00:00', 'inf']}),
    ('晚上十一点钟到晚上十二点', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 23:00:00', '2021-06-15 00:00:00']}),
    ('1月3至2月10', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-03 00:00:00', '2021-02-10 23:59:59']}),
    ('9月10号，11号，12号，13号', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-09-10 00:00:00', '2021-09-13 23:59:59']}),
    ('全天', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 00:00:00', '2021-06-14 23:59:59']}),
    ('今明两年', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-01-01 00:00:00', '2022-12-31 23:59:59']}),
]


LIMIT_AND_COLON_SPAN_CASES = [
    ('前天中午到明天晚上', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-12 12:00:00', '2021-06-15 23:59:59']}),
    ('前年11月到去年3月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-11-01 00:00:00', '2020-03-31 23:59:59']}),
    ('2014年11月到去年3月', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2014-11-01 00:00:00', '2020-03-31 23:59:59']}),
    ('2014年11月到下个月9号', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2014-11-01 00:00:00', '2021-07-09 23:59:59']}),
    ('今天下午1点到3点十分', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 13:00:00', '2021-06-14 15:10:59']}),
    ('今天下午1点10分到3点', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 13:10:00', '2021-06-14 15:00:00']}),
    ('今天下午1点半到3点', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 13:30:00', '2021-06-14 15:00:00']}),
    ('今天下午两点半到四点', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 14:30:00', '2021-06-14 16:00:00']}),
    ('明天下午两点到5点', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-15 14:00:00', '2021-06-15 17:00:00']}),
    ('下午2:30到4:30', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 14:30:00', '2021-06-14 16:30:59']}),
    ('下午2:30-4:30', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 14:30:00', '2021-06-14 16:30:59']}),
    ('下午2：30到4：30', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 14:30:00', '2021-06-14 16:30:59']}),
    ('晚上8:00到10:30', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 20:00:00', '2021-06-14 22:30:59']}),
    ('上午9:00到11:30', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 09:00:00', '2021-06-14 11:30:59']}),
    ('上午9:00到下午5:00', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 09:00:00', '2021-06-14 17:00:59']}),
    ('凌晨1:20到2:40', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:20:00', '2021-06-14 02:40:59']}),
    ('下午2:30到明天4:30', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 14:30:00', '2021-06-15 04:30:59']}),
    ('中午12：00—14:00', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 12:00:00', '2021-06-14 14:00:59']}),
    ('上一周', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-07 00:00:00', '2021-06-13 23:59:59']}),
]


LUNAR_CASES = [
    ('1991年农历8月23号', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1991-09-30 00:00:00', '1991-09-30 23:59:59']}),
    ('二零一二年农历正月十五', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2012-02-06 00:00:00', '2012-02-06 23:59:59']}),
    ('阴历二〇二一年六月', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-07-10 00:00:00', '2021-08-07 23:59:59']}),
    ('五月廿二', {'year': 2022},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-06-20 00:00:00', '2022-06-20 23:59:59']}),
    ('腊月初十', {'year': 2022},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2023-01-01 00:00:00', '2023-01-01 23:59:59']}),
    ('农历十月', {'year': 2022},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-10-25 00:00:00', '2022-11-23 23:59:59']}),
    ('农历闰四月', {'year': 2020},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-05-23 00:00:00', '2020-06-20 23:59:59']}),
    ('闰四月', {'year': 2020},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-05-23 00:00:00', '2020-06-20 23:59:59']}),
    ('闰4月', {'year': 2020},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-05-23 00:00:00', '2020-06-20 23:59:59']}),
    ('廿一', {'year': 2021, 'month': 5},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-30 00:00:00', '2021-06-30 23:59:59']}),
    ('正月', {'year': 2021, 'month': 5},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-02-12 00:00:00', '2021-03-12 23:59:59']}),
    ('去年五月初五', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-06-25 00:00:00', '2020-06-25 23:59:59']}),
    ('后年九月廿二', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2023-11-05 00:00:00', '2023-11-05 23:59:59']}),
    ('明年腊月', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-12-23 00:00:00', '2023-01-21 23:59:59']}),
    ('2012年正月初8', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2012-01-30 00:00:00', '2012-01-30 23:59:59']}),
    ('二月十五', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-03-27 00:00:00', '2021-03-27 23:59:59']}),
    ('8月十五晚上8点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-21 20:00:00', '2021-09-21 20:59:59']}),
    ('去年八月十五', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-10-01 00:00:00', '2020-10-01 23:59:59']}),
    ('腊月18', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-01-03 00:00:00', '2022-01-31 23:59:59']}),
    ('除夕晚上6点半', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-01-31 18:30:00', '2022-01-31 18:30:59']}),
    ('26年除夕晚上6点半', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2027-02-05 18:30:00', '2027-02-05 18:30:59']}),
    # 标明农历的完整日期，数字写法与汉字写法、有无 `日` 字均应按农历解析
    ('农历1962年3月18日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-04-22 00:00:00', '1962-04-22 23:59:59']}),
    ('1962年农历3月18日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-04-22 00:00:00', '1962-04-22 23:59:59']}),
    ('农历1962年03月18日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-04-22 00:00:00', '1962-04-22 23:59:59']}),
    ('农历1962年三月十八', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-04-22 00:00:00', '1962-04-22 23:59:59']}),
    ('1962年农历三月十八', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-04-22 00:00:00', '1962-04-22 23:59:59']}),
    ('农历一九六二年三月十八日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-04-22 00:00:00', '1962-04-22 23:59:59']}),
    ('农历1962年十一月十八', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-12-14 00:00:00', '1962-12-14 23:59:59']}),
    ('农历8月15日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-21 00:00:00', '2021-09-21 23:59:59']}),
    ('阴历八月十五日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-21 00:00:00', '2021-09-21 23:59:59']}),
    ('农历2021年二月廿八日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-04-09 00:00:00', '2021-04-09 23:59:59']}),
    ('农历8月15日左右', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-21 00:00:00', '2021-09-21 23:59:59']}),
    ('今年农历8月15日', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-21 00:00:00', '2021-09-21 23:59:59']}),
    ('农历去年3月5日', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-03-28 00:00:00', '2020-03-28 23:59:59']}),
    ('农历2020年4月15日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-05-07 00:00:00', '2020-05-07 23:59:59']}),
    ('农历2020年闰4月15日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-06-06 00:00:00', '2020-06-06 23:59:59']}),
    ('农历2021年12月30日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-01-31 00:00:00', '2022-01-31 23:59:59']}),
    ('农历1962年三月十八上午8点', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-04-22 08:00:00', '1962-04-22 08:59:59']}),
    # 前半段标明农历时，后半段省略的 `农历、年、月` 随前半段
    ('农历3月18日到3月20日', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-04-29 00:00:00', '2021-05-01 23:59:59']}),
    ('农历3月18日到20日', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-04-29 00:00:00', '2021-05-01 23:59:59']}),
    ('今年农历3月18日到3月20日', {'year': 2021},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-04-29 00:00:00', '2021-05-01 23:59:59']}),
    ('农历2020年12月28日到1月5日', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-02-09 00:00:00', '2021-02-16 23:59:59']}),
    # 未标明农历的日期仍按公历解析
    ('1962年3月18日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-03-18 00:00:00', '1962-03-18 23:59:59']}),
    ('1962年三月十八日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['1962-03-18 00:00:00', '1962-03-18 23:59:59']}),
    ('今年八月十五日', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-08-15 00:00:00', '2021-08-15 23:59:59']}),
]


SOLAR_TERM_SEASON_CASES = [
    ('2024年冬至', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2024-12-21 00:00:00', '2024-12-21 23:59:59']}),
    ('2017年大寒', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2018-01-20 00:00:00', '2018-01-20 23:59:59']}),
    ('20年小寒', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-01-06 00:00:00', '2021-01-06 23:59:59']}),
    ('芒种', {'year': 2021, 'month': 5},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-05 00:00:00', '2021-06-05 23:59:59']}),
    ('2021年春', {'year': 2021, 'month': 5},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-02-03 00:00:00', '2021-05-04 23:59:59']}),
    ('冬季', {'year': 2021, 'month': 5},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-11-07 00:00:00', '2022-02-02 23:59:59']}),
    ('大前年夏季', {'year': 2021},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2018-05-05 00:00:00', '2018-08-06 23:59:59']}),
]


FESTIVAL_CASES = [
    ('教师节', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-10 00:00:00', '2021-09-10 23:59:59']}),
    ('十一', {'year': 2001},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2001-10-01 00:00:00', '2001-10-01 23:59:59']}),
    ('去年元旦', {'year': 2020},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-01-01 00:00:00', '2019-01-01 23:59:59']}),
    ('去年春节', {'year': 2020},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-02-05 00:00:00', '2019-02-05 23:59:59']}),
    ('零六年端午', {'year': 2020},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2006-05-31 00:00:00', '2006-05-31 23:59:59']}),
    ('明年母亲节', {'year': 2020},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-05-09 00:00:00', '2021-05-09 23:59:59']}),
    ('2019年感恩节', {'year': 2020},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-11-28 00:00:00', '2019-11-28 23:59:59']}),
    ('国庆', {'year': 2020},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2020-10-01 00:00:00', '2020-10-01 23:59:59']}),
    ('农历元宵', {'year': 2021},
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-02-26 00:00:00', '2021-02-26 23:59:59']}),
    ('大年初十', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-02-21 00:00:00', '2021-02-21 23:59:59']}),
    ('2023年大年三十', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2024-02-09 00:00:00', '2024-02-09 23:59:59']}),
    ('去年中秋节前后', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2020-10-01 00:00:00', '2020-10-01 23:59:59']}),
]


DURATION_AND_LEGAL_CASES = [
    ('4周', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'day': 28.0}}),
    ('4周年', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'year': 4.0}}),
    ('四个星期', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'day': 28.0}}),
    ('四个多星期', None, {'type': 'time_delta', 'definition': 'blur', 'time': {'day': 28.0}}),
    ('两年半', None, {'type': 'time_delta', 'definition': 'blur', 'time': {'year': 2.5}}),
    ('17个多月', None, {'type': 'time_delta', 'definition': 'blur', 'time': {'month': 17.0}}),
    ('四年六个月', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'year': 4.0, 'month': 6.0}}),
    ('70多分钟', None, {'type': 'time_delta', 'definition': 'blur', 'time': {'minute': 70.0}}),
    ('270天', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'day': 270.0}}),
    ('27分钟7秒', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'minute': 27.0, 'second': 7.0}}),
    ('2621.2小时', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'hour': 2621.2}}),
    ('五个季度', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'month': 15.0}}),
    ('2000万小时', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'hour': 20000000.0}}),
    ('三十三年', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'year': 33.0}}),
    ('35,000个钟头', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'hour': 35000.0}}),
    ('15个交易日', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'workday': 15.0}}),
    ('五个工作日', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'workday': 5.0}}),
    ('两日', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'day': 2.0}}),
    ('俩礼拜', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'day': 14.0}}),
    ('36天5小时30分', None,
        {'type': 'time_delta', 'definition': 'accurate', 'time': {'day': 36.0, 'hour': 5.0, 'minute': 30.0}}),
    ('1刻钟', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'minute': 15.0}}),
    ('3年以上7年以下', None, {'type': 'time_delta', 'definition': 'blur', 'time': [{'year': 3.0}, {'year': 7.0}]}),
    ('十五年以上,30年以下', None,
        {'type': 'time_delta', 'definition': 'blur', 'time': [{'year': 15.0}, {'year': 30.0}]}),
    ('六个月以下', None, {'type': 'time_delta', 'definition': 'blur', 'time': [{'zero': True}, {'month': 6.0}]}),
    ('三十年以上', None, {'type': 'time_delta', 'definition': 'blur', 'time': [{'year': 30.0}, {'infinite': True}]}),
    ('90日', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'day': 90.0}}),
    ('30日', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-30 00:00:00', '2021-06-30 23:59:59']}),
    ('24年', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2024-01-01 00:00:00', '2024-12-31 23:59:59']}),
    ('30~90日', None, {'type': 'time_delta', 'definition': 'blur', 'time': [{'day': 30.0}, {'day': 90.0}]}),
    ('大半天', None, {'type': 'time_delta', 'definition': 'blur', 'time': [{'day': 0.5}, {'day': 0.9}]}),
    ('6天5晚', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'day': 6.0}}),
    ('三天三夜', None, {'type': 'time_delta', 'definition': 'accurate', 'time': {'day': 3.0}}),
    ('七载春秋', None, {'type': 'time_delta', 'definition': 'blur', 'time': {'year': 7.0}}),
    ('3天——8天', None, {'type': 'time_delta', 'definition': 'blur', 'time': [{'day': 3.0}, {'day': 8.0}]}),
    ('13天—8周', None, {'type': 'time_delta', 'definition': 'blur', 'time': [{'day': 13.0}, {'day': 56.0}]}),
    ('13—18天', None, {'type': 'time_delta', 'definition': 'blur', 'time': [{'day': 13.0}, {'day': 18.0}]}),
    ('两万四千到3万秒', None,
        {'type': 'time_delta', 'definition': 'blur', 'time': [{'second': 24000.0}, {'second': 30000.0}]}),
    ('3~6个月', None, {'type': 'time_delta', 'definition': 'blur', 'time': [{'month': 3.0}, {'month': 6.0}]}),
    ('100到200个小时', None,
        {'type': 'time_delta', 'definition': 'blur', 'time': [{'hour': 100.0}, {'hour': 200.0}]}),
]


DELTA_TO_POINT_OR_SPAN_CASES = [
    ('20天以后', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['2021-07-04 00:00:00', 'inf']}),
    ('20天后', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-07-04 00:00:00', '2021-07-04 23:59:59']}),
    ('两天之前', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['-inf', '2021-06-12 23:59:59']}),
    ('三个多月以来', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-03-01 00:00:00', '2021-06-14 01:06:40']}),
    ('20多个月之后', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['2023-02-01 00:00:00', 'inf']}),
    ('七年半后', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2028-12-01 00:00:00', '2028-12-31 23:59:59']}),
    ('七年后', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2028-01-01 00:00:00', '2028-12-31 23:59:59']}),
    ('半钟头后', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-06-14 01:36:40', '2021-06-14 02:06:59']}),
    ('5个交易日之后', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-21 00:00:00', 'inf']}),
    ('15个工作日内', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2021-07-05 23:59:59']}),
    ('60日内', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2021-08-13 23:59:59']}),
    ('半年后', [2019, 6],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2019-11-01 00:00:00', '2019-11-30 23:59:59']}),
    ('一年半后', [2019],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2020-07-01 00:00:00', '2020-07-31 23:59:59']}),
    ('3年以前', [2019], {'type': 'time_span', 'definition': 'blur', 'time': ['-inf', '2016-12-31 23:59:59']}),
    ('3年半前', [2019, 5],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2015-10-01 00:00:00', '2015-10-31 23:59:59']}),
    ('3年半以前', [2019], {'type': 'time_span', 'definition': 'blur', 'time': ['-inf', '2015-07-31 23:59:59']}),
    ('3年半以后', [2019], {'type': 'time_span', 'definition': 'blur', 'time': ['2022-07-01 00:00:00', 'inf']}),
    ('3年半以内', [2019],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2019-01-01 00:00:00', '2022-07-31 23:59:59']}),
    ('3年半以内', [2019, 9],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2019-09-01 00:00:00', '2023-03-31 23:59:59']}),
    ('3年半以来', [2019, 9],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2016-03-01 00:00:00', '2019-09-30 23:59:59']}),
    ('3年半以来', [2019, 8, 22],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2016-02-01 00:00:00', '2019-08-22 23:59:59']}),
    ('3年多以来', [2019, 8, 22],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2016-01-01 00:00:00', '2019-08-22 23:59:59']}),
    ('3个多月以来', [2019, 8, 22],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2019-05-01 00:00:00', '2019-08-22 23:59:59']}),
    ('两个半月以内', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 01:06:40', '2021-08-29 23:59:59']}),
    ('两个半月前', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-02-27 00:00:00', '2021-03-30 23:59:59']}),
    ('两个半月以前', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['-inf', '2021-03-30 23:59:59']}),
    ('半月以后', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-29 00:00:00', 'inf']}),
    ('十个多月后', [2019, 9],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2020-07-01 00:00:00', '2020-07-31 23:59:59']}),
    ('十个半月后', [2019, 9],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2020-07-16 00:00:00', '2020-08-15 23:59:59']}),
    ('17天后', [2019, 2, 18],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-03-07 00:00:00', '2019-03-07 23:59:59']}),
    ('17天内', [2019, 2, 18],
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-02-18 00:00:00', '2019-03-07 23:59:59']}),
    ('7天半以来', [2019, 2, 18],
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-02-10 12:00:00', '2019-02-18 23:59:59']}),
    ('一天半以来', [2019, 2, 18, 7],
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-02-16 19:00:00', '2019-02-18 07:59:59']}),
    ('30天后', [2019, 2, 18, 7],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-03-20 00:00:00', '2019-03-20 23:59:59']}),
    ('6个小时前', [2019, 2, 18, 7],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-02-18 00:00:00', '2019-02-18 01:00:00']}),
    ('60小时前', [2019, 2, 18, 7],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-02-15 18:00:00', '2019-02-15 19:00:00']}),
    ('半小时前', [2019, 2, 18, 7],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-02-18 06:00:00', '2019-02-18 06:30:00']}),
    ('半小时以后', [2019, 2, 18, 7],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2019-02-18 07:30:00', 'inf']}),
    ('一个半小时后', [2019, 2, 18, 7, 18],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-02-18 08:48:00', '2019-02-18 09:48:59']}),
    ('半小时内', [2019, 2, 18, 7, 18],
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-02-18 07:18:00', '2019-02-18 07:48:59']}),
    ('17钟头后', [2019, 2, 18, 7, 18],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-02-19 00:18:00', '2019-02-19 01:18:59']}),
    ('17分钟后', [2019, 2, 18, 7, 18],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-02-18 07:35:00', '2019-02-18 07:36:00']}),
    ('90分钟以内', [2019, 2, 18, 7, 18],
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-02-18 07:18:00', '2019-02-18 08:48:00']}),
    ('92分钟以前', [2019, 2, 18, 7, 18],
        {'type': 'time_span', 'definition': 'blur', 'time': ['-inf', '2019-02-18 05:46:00']}),
    ('一分钟半以前', [2019, 2, 18, 7, 18],
        {'type': 'time_span', 'definition': 'blur', 'time': ['-inf', '2019-02-18 07:16:30']}),
    ('一分半钟前', [2019, 2, 18, 7, 18, 40],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-02-18 07:16:10', '2019-02-18 07:17:10']}),
    ('十三分半以内', [2019, 2, 18, 7, 18, 40],
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2019-02-18 07:18:40', '2019-02-18 07:32:10']}),
    ('十三秒后', [2019, 2, 18, 7, 18, 23],
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2019-02-18 07:18:36', '2019-02-18 07:18:37']}),
    ('十三秒钟以后', [2019, 2, 18, 7, 18, 23],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2019-02-18 07:18:36', 'inf']}),
    ('三个季度后', [2019, 2, 18, 7],
        {'type': 'time_span', 'definition': 'blur', 'time': ['2019-11-01 00:00:00', '2019-11-30 23:59:59']}),
    ('4周后', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-07-12 00:00:00', '2021-07-18 23:59:59']}),
]


ORDINAL_DELTA_CASES = [
    ('第三天上午', TS_1,
        {'type': 'time_point', 'definition': 'blur', 'time': ['2021-06-16 07:00:00', '2021-06-16 11:59:59']}),
    ('第三天起', TS_1, {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-16 00:00:00', 'inf']}),
    ('第七年', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2027-01-01 00:00:00', '2027-12-31 23:59:59']}),
    ('2025年第一天早上8点半', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2025-01-01 08:30:00', '2025-01-01 08:30:59']}),
    ("2023年第十天早上8点", TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2023-01-10 08:00:00', '2023-01-10 08:59:59']}),
]


RELATIVE_WINDOW_SPAN_CASES = [
    ('未来2个月', {'year': 2021, 'month': 7},
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-07-01 00:00:00', '2021-08-31 23:59:59']}),
    ('未来两个月', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 01:06:40', '2021-08-13 23:59:59']}),
    ('未来5年内', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 01:06:40', '2026-06-13 23:59:59']}),
    ('未来7天', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2021-06-21 01:06:40']}),
    ('未来48小时', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:06:40', '2021-06-16 01:06:40']}),
    ('未来七十二小时内', {'year': 2021, 'month': 7, 'day': 3, 'hour': 14, 'minute': 32},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-07-03 14:32:00', '2021-07-06 14:32:59']}),
    ('今后10年', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-14 01:06:40', '2031-06-12 23:59:59']}),
    ('2024年内', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2024-01-01 00:00:00', '2024-12-31 23:59:59']}),
    ('过去的一周', {'year': 2021, 'month': 7, 'day': 31, 'hour': 14, 'minute': 32},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-07-24 14:32:00', '2021-07-31 14:32:59']}),
    ('过去的一年', {'year': 2021, 'month': 7, 'day': 31, 'hour': 14, 'minute': 32},
        {'type': 'time_span', 'definition': 'blur', 'time': ['2020-07-31 00:00:00', '2021-07-31 14:32:59']}),
    ('过去5分钟', {'year': 2021, 'month': 7, 'day': 31, 'hour': 14, 'minute': 32},
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-07-31 14:27:00', '2021-07-31 14:32:59']}),
    ('过去的50分钟里', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 00:16:40', '2021-06-14 01:06:40']}),
    ('再过半个小时', TS_1, {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 01:36:40', 'inf']}),
    ('过两天', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['2021-06-16 00:00:00', 'inf']}),
    ('过十周', TS_1, {'type': 'time_span', 'definition': 'blur', 'time': ['2021-08-23 00:00:00', 'inf']}),
    ('近30天', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-05-15 01:06:40', '2021-06-14 01:06:40']}),
    ('近三个月', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-03-14 00:00:00', '2021-06-14 01:06:40']}),
    ('近三月', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-03-14 00:00:00', '2021-06-14 01:06:40']}),
    ('近仨月', TS_1,
        {'type': 'time_span', 'definition': 'blur', 'time': ['2021-03-14 00:00:00', '2021-06-14 01:06:40']}),
    ('最近10分钟', TS_1,
        {'type': 'time_span', 'definition': 'accurate', 'time': ['2021-06-14 00:56:40', '2021-06-14 01:06:40']}),
]


TIME_PERIOD_CASES = [
    ('每周二周四上午九点', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 7}, 'point': {
        'time': ['2021-06-15 09:00:00', '2021-06-15 09:59:59'], 'string': '周二周四上午九点'}}}),
    ('每年', TS_1,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'year': 1}, 'point': None}}),
    ('每年9月', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'year': 1}, 'point': {
        'time': ['2021-09-01 00:00:00', '2021-09-30 23:59:59'], 'string': '9月'}}}),
    ('每月4号', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'month': 1}, 'point': {
        'time': ['2021-06-04 00:00:00', '2021-06-04 23:59:59'], 'string': '4号'}}}),
    ('每半年', TS_1,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'year': 0.5}, 'point': None}}),
    ('每周三', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 7}, 'point': {
        'time': ['2021-06-16 00:00:00', '2021-06-16 23:59:59'], 'string': '周三'}}}),
    ('每半个钟头', TS_1,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'hour': 0.5}, 'point': None}}),
    ('每隔3天', TS_1,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 3.0}, 'point': None}}),
    ('每年母亲节', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'year': 1}, 'point': {
        'time': ['2021-05-09 00:00:00', '2021-05-09 23:59:59'], 'string': '母亲节'}}}),
    ('每天晚上8点', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 1}, 'point': {
        'time': ['2021-06-14 20:00:00', '2021-06-14 20:59:59'], 'string': '晚上8点'}}}),
    ('每个星期天早上9点一刻', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 7}, 'point': {
        'time': ['2021-06-20 09:15:00', '2021-06-20 09:15:59'], 'string': '周天早上9点一刻'}}}),
    ('每个工作日的下午三点', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 1}, 'point': {
        'time': ['2021-06-14 15:00:00', '2021-06-14 15:59:59'], 'string': '下午三点'}}}),
    ('每隔200秒', TS_1,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'second': 200.0}, 'point': None}}),
    ('每年秋天', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'year': 1}, 'point': {
        'time': ['2021-08-07 00:00:00', '2021-11-06 23:59:59'], 'string': '秋天'}}}),
    ('每个周末九点', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 7}, 'point': {
        'time': ['2021-06-20 09:00:00', '2021-06-20 09:59:59'], 'string': '周末九点'}}}),
    ('每年9月到11月', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'year': 1},
        'point': {'time': [
        '2021-09-01 00:00:00',
        '2021-11-30 23:59:59'],
        'string': '9月到11月'}}}),
    ('每周六上午9点到11点', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 7},
        'point': {'time': [
        '2021-06-19 09:00:00',
        '2021-06-19 11:00:00'],
        'string': '周六上午9点到11点'}}}),
    ('每天晚上8点——9点', TS_1, {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 1},
        'point': {'time': [
        '2021-06-14 20:00:00',
        '2021-06-14 21:00:00'],
        'string': '晚上8点——9点'}}}),
]


RET_FUTURE_CASES = [
    ('8号晚上9点', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-10-08 21:00:00', '2021-10-08 21:59:59']}),
    ('1号晚上9点', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-10-01 21:00:00', '2021-10-01 21:59:59']}),
    ('3月8号', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-03-08 00:00:00', '2022-03-08 23:59:59']}),
    ('10月8号', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-10-08 00:00:00', '2022-10-08 23:59:59']}),
    ('周一', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-06 00:00:00', '2021-09-06 23:59:59']}),
    ('妇女节', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2022-03-08 00:00:00', '2022-03-08 23:59:59']}),
    ('下午三点', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-02 15:00:00', '2021-09-02 15:59:59']}),
    ('下午4点', TS_2,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-09-01 16:00:00', '2021-09-01 16:59:59']}),
]


PERIOD_MULTI_RESULTS_CASES = [
    ('每周二周四上午九点', TS_1, 4,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 7}, 'point': {
        'time': [['2021-06-15 09:00:00', '2021-06-15 09:59:59'],
        ['2021-06-17 09:00:00', '2021-06-17 09:59:59'],
        ['2021-06-22 09:00:00', '2021-06-22 09:59:59'],
        ['2021-06-24 09:00:00', '2021-06-24 09:59:59']], 'string': '周二周四上午九点'}}}
        ),
    ('每周工作日9点', TS_1, 20,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 7}, 'point': {'time': [
        ['2021-06-14 09:00:00', '2021-06-14 09:59:59'], ['2021-06-15 09:00:00', '2021-06-15 09:59:59'],
        ['2021-06-16 09:00:00', '2021-06-16 09:59:59'], ['2021-06-17 09:00:00', '2021-06-17 09:59:59'],
        ['2021-06-18 09:00:00', '2021-06-18 09:59:59'], ['2021-06-21 09:00:00', '2021-06-21 09:59:59'],
        ['2021-06-22 09:00:00', '2021-06-22 09:59:59'], ['2021-06-23 09:00:00', '2021-06-23 09:59:59'],
        ['2021-06-24 09:00:00', '2021-06-24 09:59:59'], ['2021-06-25 09:00:00', '2021-06-25 09:59:59'],
        ['2021-06-28 09:00:00', '2021-06-28 09:59:59'], ['2021-06-29 09:00:00', '2021-06-29 09:59:59'],
        ['2021-06-30 09:00:00', '2021-06-30 09:59:59'], ['2021-07-01 09:00:00', '2021-07-01 09:59:59'],
        ['2021-07-02 09:00:00', '2021-07-02 09:59:59'], ['2021-07-05 09:00:00', '2021-07-05 09:59:59'],
        ['2021-07-06 09:00:00', '2021-07-06 09:59:59'], ['2021-07-07 09:00:00', '2021-07-07 09:59:59'],
        ['2021-07-08 09:00:00', '2021-07-08 09:59:59'], ['2021-07-09 09:00:00', '2021-07-09 09:59:59']],
        'string': '9点'}}}),
    ('每个工作日9点', TS_1, 20,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 1}, 'point': {'time': [
        ['2021-06-14 09:00:00', '2021-06-14 09:59:59'], ['2021-06-15 09:00:00', '2021-06-15 09:59:59'],
        ['2021-06-16 09:00:00', '2021-06-16 09:59:59'], ['2021-06-17 09:00:00', '2021-06-17 09:59:59'],
        ['2021-06-18 09:00:00', '2021-06-18 09:59:59'], ['2021-06-21 09:00:00', '2021-06-21 09:59:59'],
        ['2021-06-22 09:00:00', '2021-06-22 09:59:59'], ['2021-06-23 09:00:00', '2021-06-23 09:59:59'],
        ['2021-06-24 09:00:00', '2021-06-24 09:59:59'], ['2021-06-25 09:00:00', '2021-06-25 09:59:59'],
        ['2021-06-28 09:00:00', '2021-06-28 09:59:59'], ['2021-06-29 09:00:00', '2021-06-29 09:59:59'],
        ['2021-06-30 09:00:00', '2021-06-30 09:59:59'], ['2021-07-01 09:00:00', '2021-07-01 09:59:59'],
        ['2021-07-02 09:00:00', '2021-07-02 09:59:59'], ['2021-07-05 09:00:00', '2021-07-05 09:59:59'],
        ['2021-07-06 09:00:00', '2021-07-06 09:59:59'], ['2021-07-07 09:00:00', '2021-07-07 09:59:59'],
        ['2021-07-08 09:00:00', '2021-07-08 09:59:59'], ['2021-07-09 09:00:00', '2021-07-09 09:59:59']],
        'string': '9点'}}}),
    ('每周六上午9点', TS_1, 4,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'day': 7}, 'point': {
        'time': [['2021-06-19 09:00:00', '2021-06-19 09:59:59'],
        ['2021-06-26 09:00:00', '2021-06-26 09:59:59'],
        ['2021-07-03 09:00:00', '2021-07-03 09:59:59'],
        ['2021-07-10 09:00:00', '2021-07-10 09:59:59']], 'string': '周六上午9点'}}}
        ),
    ('每年春节', TS_1, 4,
        {'type': 'time_period', 'definition': 'accurate', 'time': {'delta': {'year': 1}, 'point': {
        'time': [['2021-02-12 00:00:00', '2021-02-12 23:59:59'],
        ['2022-02-01 00:00:00', '2022-02-01 23:59:59'],
        ['2023-01-22 00:00:00', '2023-01-22 23:59:59'],
        ['2024-02-10 00:00:00', '2024-02-10 23:59:59']], 'string': '春节'}}}
        ),
]


LUNAR_DISABLED_CASES = [
    ('四月十三', TS_1,
        {'type': 'time_point', 'definition': 'accurate', 'time': ['2021-04-13 00:00:00', '2021-04-13 23:59:59']}),
]


SPAN_UNIT_COMPENSATION_CASES = [
    ('今天下午一点半到三点', '2025-11-19 13:30:00', '2025-11-19 15:00:00'),
    ('今天一点半到三点', '2025-11-19 01:30:00', '2025-11-19 03:00:00'),
    ('今天下午两点半到四点', '2025-11-19 14:30:00', '2025-11-19 16:00:00'),
    ('今天下午一点一刻到三点', '2025-11-19 13:15:00', '2025-11-19 15:00:00'),
    ('今天下午1点30到3点', '2025-11-19 13:30:00', '2025-11-19 15:00:00'),
    ('2017年9月10日11:00至2018年', '2017-09-10 11:00:00', '2018-12-31 23:59:59'),
    ('2020-05-26到28日', '2020-05-26 00:00:00', '2020-05-28 23:59:59'),
    ('下午2到5点', '2025-11-19 14:00:00', '2025-11-19 17:00:00'),
    ('9~12点半', '2025-11-19 09:00:00', '2025-11-19 12:30:59'),
    ('2019年4月12-19日', '2019-04-12 00:00:00', '2019-04-19 23:59:59'),
    ('2019年1-五月', '2019-01-01 00:00:00', '2019-05-31 23:59:59'),
    ('1985到89年9月', '1985-01-01 00:00:00', '1989-09-30 23:59:59'),
]

LIMIT_MONTH_CROSSES_YEAR_CASES = [
    ('上上个月', [2026, 2, 10, 8, 0, 0], '2025-12-01', '2025-12-31'),
    ('上上个月', [2026, 1, 10, 8, 0, 0], '2025-11-01', '2025-11-30'),
    ('上上个月', [2026, 3, 10, 8, 0, 0], '2026-01-01', '2026-01-31'),
    ('上个月', [2026, 1, 10, 8, 0, 0], '2025-12-01', '2025-12-31'),
    ('上个月', [2026, 2, 10, 8, 0, 0], '2026-01-01', '2026-01-31'),
    ('下下个月', [2026, 11, 10, 8, 0, 0], '2027-01-01', '2027-01-31'),
    ('下下个月', [2026, 12, 10, 8, 0, 0], '2027-02-01', '2027-02-28'),
    ('下下个月', [2023, 12, 10, 8, 0, 0], '2024-02-01', '2024-02-29'),
    ('下下个月', [2026, 10, 10, 8, 0, 0], '2026-12-01', '2026-12-31'),
    ('下个月', [2026, 12, 10, 8, 0, 0], '2027-01-01', '2027-01-31'),
    ('次月', [2026, 12, 10, 8, 0, 0], '2027-01-01', '2027-01-31'),
    ('上个月后3天', [2024, 2, 23, 12, 0, 0], '2024-01-29', '2024-01-31'),
]

OPTIONAL_MONTH_DAY_SPAN_CASES = [
    ('2月后3天', '2024-02-27', '2024-02-29'),
    ('4月后3天', '2024-04-28', '2024-04-30'),
    ('1月后3天', '2024-01-29', '2024-01-31'),
    ('2月', '2024-02-01', '2024-02-29'),
    ('本月', '2024-02-01', '2024-02-29'),
    ('2月前3天', '2024-02-01', '2024-02-03'),
    ('下个月后3天', '2024-03-29', '2024-03-31'),
    ('上个月后3天', '2024-01-29', '2024-01-31'),
]


class TestStandardDateAndNumeric:
    """标准数字、年月日、季度、世纪年代、年份内范围月"""

    @pytest.mark.parametrize('text, time_base, expected', NUMERIC_CASES, ids=_make_ids(NUMERIC_CASES))
    def test_numeric_formats(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', STANDARD_YMD_CASES, ids=_make_ids(STANDARD_YMD_CASES))
    def test_standard_ymd(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', QUARTER_CASES, ids=_make_ids(QUARTER_CASES))
    def test_quarter(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', CENTURY_DECADE_CASES, ids=_make_ids(CENTURY_DECADE_CASES))
    def test_century_and_decade(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', MONTH_RANGE_IN_YEAR_CASES, ids=_make_ids(MONTH_RANGE_IN_YEAR_CASES))
    def test_month_range_in_year(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)


class TestRelativeAndFuzzyDate:
    """相对年月/日、跨年月份、模糊修饰词与前后推算"""

    @pytest.mark.parametrize('text, time_base, expected', FUZZY_MONTH_CASES, ids=_make_ids(FUZZY_MONTH_CASES))
    def test_fuzzy_month(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', RELATIVE_YMD_CASES, ids=_make_ids(RELATIVE_YMD_CASES))
    def test_relative_ymd(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', FUZZY_MODIFIER_CASES, ids=_make_ids(FUZZY_MODIFIER_CASES))
    def test_fuzzy_modifier_and_day(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize(
        'text, time_base, first_day, last_day',
        LIMIT_MONTH_CROSSES_YEAR_CASES,
        ids=_make_ids(LIMIT_MONTH_CROSSES_YEAR_CASES),
    )
    def test_limit_month_crosses_year(self, text, time_base, first_day, last_day):
        """上上个月 / 下下个月跨年回绕"""
        expected = {
            'type': 'time_point',
            'definition': 'accurate',
            'time': [first_day + ' 00:00:00', last_day + ' 23:59:59'],
        }
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize(
        'text, first_day, last_day',
        OPTIONAL_MONTH_DAY_SPAN_CASES,
        ids=[c[0] for c in OPTIONAL_MONTH_DAY_SPAN_CASES],
    )
    def test_optional_month_day_span_strict(self, text, first_day, last_day):
        """strict=True 下月份与月内前后 N 天范围"""
        expected = {
            'type': 'time_point',
            'definition': 'accurate',
            'time': [first_day + ' 00:00:00', last_day + ' 23:59:59'],
        }
        _assert_parse_time(text, [2024, 2, 23, 12, 0, 0], expected, strict=True)


class TestWeekExpression:
    """月内第 N 周、星期几、年内第 N 周"""

    @pytest.mark.parametrize('text, time_base, expected', NTH_WEEK_OF_MONTH_CASES, ids=_make_ids(NTH_WEEK_OF_MONTH_CASES))
    def test_nth_week_of_month(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', WEEKDAY_AND_YEAR_WEEK_CASES, ids=_make_ids(WEEKDAY_AND_YEAR_WEEK_CASES))
    def test_weekday_and_year_week(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)


class TestClockTime:
    """年月日时分秒、冒号时钟、刻/半/模糊时段"""

    @pytest.mark.parametrize('text, time_base, expected', YMD_HMS_CASES, ids=_make_ids(YMD_HMS_CASES))
    def test_ymd_hms(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', COLON_AND_SUBHOUR_CLOCK_CASES, ids=_make_ids(COLON_AND_SUBHOUR_CLOCK_CASES))
    def test_colon_and_subhour_clock(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', FUZZY_CLOCK_CASES, ids=_make_ids(FUZZY_CLOCK_CASES))
    def test_fuzzy_clock(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)


class TestTimeSpan:
    """时间范围（从…至…、limit 型、冒号时段、严格模式单位补全）"""

    @pytest.mark.parametrize('text, time_base, expected', FROM_TO_SPAN_CASES, ids=_make_ids(FROM_TO_SPAN_CASES))
    def test_from_to_span(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', LIMIT_AND_COLON_SPAN_CASES, ids=_make_ids(LIMIT_AND_COLON_SPAN_CASES))
    def test_limit_and_colon_span(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize(
        'text, start_time, end_time',
        SPAN_UNIT_COMPENSATION_CASES,
        ids=[c[0] for c in SPAN_UNIT_COMPENSATION_CASES],
    )
    def test_unit_compensation_strict(self, text, start_time, end_time):
        """strict=True 下起始时间已完整时不应误补单位"""
        expected = {
            'type': 'time_span',
            'definition': 'accurate',
            'time': [start_time, end_time],
        }
        _assert_parse_time(text, [2025, 11, 19, 8, 0, 0], expected, strict=True)


class TestLunarSolarTermFestival:
    """农历、节气、季节、节日"""

    @pytest.mark.parametrize('text, time_base, expected', LUNAR_CASES, ids=_make_ids(LUNAR_CASES))
    def test_lunar_date(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text', [
        '农历2021年4月30日',  # 2021 年农历四月仅 29 天
        '农历2021年12月31日',
        '农历2020年闰5月15日',  # 2020 年闰四月，无闰五月
    ])
    def test_nonexistent_lunar_date(self, text):
        with pytest.raises(ValueError):
            jio.parse_time(text, time_base=TS_1)

    @pytest.mark.parametrize('text, time_base, expected', SOLAR_TERM_SEASON_CASES, ids=_make_ids(SOLAR_TERM_SEASON_CASES))
    def test_solar_term_and_season(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', FESTIVAL_CASES, ids=_make_ids(FESTIVAL_CASES))
    def test_festival(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)


class TestTimeDelta:
    """时长、法律时间、时长偏移转时间点/范围、序数、未来/过去/近窗口"""

    @pytest.mark.parametrize('text, time_base, expected', DURATION_AND_LEGAL_CASES, ids=_make_ids(DURATION_AND_LEGAL_CASES))
    def test_duration_and_legal_range(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', DELTA_TO_POINT_OR_SPAN_CASES, ids=_make_ids(DELTA_TO_POINT_OR_SPAN_CASES))
    def test_delta_to_point_or_span(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', ORDINAL_DELTA_CASES, ids=_make_ids(ORDINAL_DELTA_CASES))
    def test_ordinal_delta(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize('text, time_base, expected', RELATIVE_WINDOW_SPAN_CASES, ids=_make_ids(RELATIVE_WINDOW_SPAN_CASES))
    def test_relative_window_span(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)


class TestTimePeriodAndOptions:
    """时间周期、period_results_num、ret_future、lunar_date 参数控制"""

    @pytest.mark.parametrize('text, time_base, expected', TIME_PERIOD_CASES, ids=_make_ids(TIME_PERIOD_CASES))
    def test_time_period(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected)

    @pytest.mark.parametrize(
        'text, time_base, period_results_num, expected',
        PERIOD_MULTI_RESULTS_CASES,
        ids=_make_ids(PERIOD_MULTI_RESULTS_CASES),
    )
    def test_time_period_multi_results(self, text, time_base, period_results_num, expected):
        _assert_parse_time(text, time_base, expected, period_results_num=period_results_num)

    @pytest.mark.parametrize('text, time_base, expected', RET_FUTURE_CASES, ids=_make_ids(RET_FUTURE_CASES))
    def test_ret_future(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected, ret_future=True)

    @pytest.mark.parametrize('text, time_base, expected', LUNAR_DISABLED_CASES, ids=_make_ids(LUNAR_DISABLED_CASES))
    def test_lunar_date_disabled(self, text, time_base, expected):
        _assert_parse_time(text, time_base, expected, lunar_date=False)
