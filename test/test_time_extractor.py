# -*- coding=utf-8 -*-
"""测试时间实体抽取工具 jio.ner.extract_time"""

import pytest

import jionlp as jio

FIXED_TIME_BASE = [2021, 6, 14, 1, 6, 40]


EXTRACT_POSITIVE_CASES = [
    pytest.param('大概六天后的3时1刻需要处理东西', [{'text': '六天后的3时1刻', 'offset': [2, 10], 'type': 'time_point'}], id='六天后的3时1刻'),
    pytest.param('时间定于2021年4月20日11:00时至2021年4月25日17:00时。', [{'text': '2021年4月20日11:00时至2021年4月25日17:00时', 'offset': [4, 37], 'type': 'time_span'}], id='2021年4月20日11:00时至25日'),
    pytest.param('今年腊月18000吨物品被寄出。', [{'text': '今年腊月', 'offset': [0, 4], 'type': 'time_point'}], id='今年腊月18000吨'),
    pytest.param('腊月18，已经过了好几天。', [{'text': '腊月18', 'offset': [0, 4], 'type': 'time_point'}], id='腊月18'),
    pytest.param('住在南京网2021-09-21热度 578瞰地', [{'text': '2021-09-21', 'offset': [5, 15], 'type': 'time_point'}], id='2021-09-21'),
    pytest.param('根据财税2016 36号文', [{'text': '2016', 'offset': [4, 8], 'type': 'time_span'}], id='财税2016'),
    pytest.param('他在10月22出生', [{'text': '10月22', 'offset': [2, 7], 'type': 'time_point'}], id='10月22'),
    pytest.param('1月3至2月10', [{'text': '1月3至2月10', 'offset': [0, 8], 'type': 'time_span'}], id='1月3至2月10'),
    pytest.param('查询20240307计划', [{'text': '20240307', 'offset': [2, 10], 'type': 'time_point'}], id='20240307'),
    pytest.param('是一个十一点的事', [{'text': '十一点', 'offset': [3, 6], 'type': 'time_point'}], id='十一点'),
    pytest.param('下下下周一', [{'text': '下下下周一', 'offset': [0, 5], 'type': 'time_point'}], id='下下下周一'),
    pytest.param('上上个月五号', [{'text': '上上个月五号', 'offset': [0, 6], 'type': 'time_point'}], id='上上个月五号'),
    pytest.param('下下个季度', [{'text': '下下个季度', 'offset': [0, 5], 'type': 'time_span'}], id='下下个季度'),
    pytest.param('去年年底', [{'text': '去年年底', 'offset': [0, 4], 'type': 'time_span'}], id='去年年底'),
    pytest.param('最近一个月', [{'text': '最近一个月', 'offset': [0, 5], 'type': 'time_span'}], id='issue184_最近一个月'),
    pytest.param('近一个月', [{'text': '近一个月', 'offset': [0, 4], 'type': 'time_span'}], id='issue184_近一个月'),
    pytest.param('请查询最近一个月的天气', [{'text': '最近一个月', 'offset': [3, 8], 'type': 'time_span'}], id='issue184_句子中的最近一个月'),
    pytest.param('最近10分钟', [{'text': '最近10分钟', 'offset': [0, 6], 'type': 'time_span'}], id='issue184_最近10分钟'),
    pytest.param('最近的3个月', [{'text': '最近的3个月', 'offset': [0, 6], 'type': 'time_span'}], id='issue184_最近的3个月'),
    pytest.param('火车晚点三五分钟', [{'text': '三五分钟', 'offset': [4, 8], 'type': 'time_delta'}], id='issue115_晚点三五分钟'),
    pytest.param('上世纪七八十年代', [{'text': '上世纪', 'offset': [0, 3], 'type': 'time_span'}], id='issue115_上世纪七八十年代'),
    pytest.param('两三天后回来', [{'text': '三天后', 'offset': [1, 4], 'type': 'time_point'}], id='issue115_两三天后'),
    pytest.param('两三年半', [{'text': '三年半', 'offset': [1, 4], 'type': 'time_delta'}], id='issue115_两三年半'),
    pytest.param('上周二三个小时', [{'text': '上周', 'offset': [0, 2], 'type': 'time_point'}], id='issue115_上周二三个小时'),
    pytest.param('每周两三天在家', [{'text': '每周', 'offset': [0, 2], 'type': 'time_period'}, {'text': '两三天', 'offset': [2, 5], 'type': 'time_delta'}], id='issue115_每周两三天'),
    pytest.param('九点一两个小时', [{'text': '九点', 'offset': [0, 2], 'type': 'time_point'}, {'text': '一两个小时', 'offset': [2, 7], 'type': 'time_delta'}], id='issue115_九点一两个小时'),
    pytest.param('九点两三个小时', [{'text': '九点', 'offset': [0, 2], 'type': 'time_point'}, {'text': '两三个小时', 'offset': [2, 7], 'type': 'time_delta'}], id='issue115_九点两三个小时'),
    pytest.param('上半年两三个月没上班', [{'text': '上半年', 'offset': [0, 3], 'type': 'time_span'}, {'text': '两三个月', 'offset': [3, 7], 'type': 'time_delta'}], id='issue115_上半年两三个月'),
    pytest.param('五月二十三四天', [{'text': '五月', 'offset': [0, 2], 'type': 'time_point'}, {'text': '二十三四天', 'offset': [2, 7], 'type': 'time_delta'}], id='issue115_五月二十三四天'),
    pytest.param('每天一小时二三十分钟', [{'text': '每天', 'offset': [0, 2], 'type': 'time_period'}, {'text': '一小时二三十分钟', 'offset': [2, 10], 'type': 'time_delta'}], id='issue115_每天一小时二三十分钟'),
    pytest.param('每天运动一两个小时以上', [{'text': '每天', 'offset': [0, 2], 'type': 'time_period'}, {'text': '一两个小时', 'offset': [4, 9], 'type': 'time_delta'}], id='issue115_一两个小时以上'),
    pytest.param('初二的三天', [{'text': '初二', 'offset': [0, 2], 'type': 'time_point'}, {'text': '三天', 'offset': [3, 5], 'type': 'time_delta'}], id='issue115_初二的三天'),
    pytest.param('大年三十两三个小时', [{'text': '大年三十', 'offset': [0, 4], 'type': 'time_point'}, {'text': '两三个小时', 'offset': [4, 9], 'type': 'time_delta'}], id='issue115_大年三十两三个小时'),
    pytest.param('五一的十五六天', [{'text': '五一', 'offset': [0, 2], 'type': 'time_point'}, {'text': '十五六天', 'offset': [3, 7], 'type': 'time_delta'}], id='issue115_五一的十五六天'),
    pytest.param('三月二十 一两天', [{'text': '三月二十', 'offset': [0, 4], 'type': 'time_point'}, {'text': '一两天', 'offset': [5, 8], 'type': 'time_delta'}], id='issue115_三月二十 一两天'),
    pytest.param('十月十 十五六天', [{'text': '十月', 'offset': [0, 2], 'type': 'time_point'}, {'text': '十五六天', 'offset': [4, 8], 'type': 'time_delta'}], id='issue115_十月十 十五六天'),
    pytest.param('十点十分两三分钟后', [{'text': '三分钟后', 'offset': [5, 9], 'type': 'time_point'}], id='issue115_十点十分两三分钟后'),
    pytest.param('会议三十的二三十天', [{'text': '二三十天', 'offset': [5, 9], 'type': 'time_delta'}], id='issue115_会议三十的二三十天'),
    pytest.param('二十两三分钟', [{'text': '两三分钟', 'offset': [2, 6], 'type': 'time_delta'}], id='issue115_二十两三分钟'),
    pytest.param('一周、七八天', [{'text': '一周', 'offset': [0, 2], 'type': 'time_delta'}, {'text': '七八天', 'offset': [3, 6], 'type': 'time_delta'}], id='issue115_一周、七八天'),
    pytest.param('九点五六个季度一两个小时', [{'text': '九点', 'offset': [0, 2], 'type': 'time_point'}, {'text': '一两个小时', 'offset': [7, 12], 'type': 'time_delta'}], id='issue115_九点五六个季度一两个小时'),
    pytest.param('三分钟的二三分钟以上', [{'text': '三分钟', 'offset': [0, 3], 'type': 'time_delta'}], id='issue115_三分钟的二三分钟以上'),
    pytest.param('下午两三点', [{'text': '下午两三点', 'offset': [0, 5], 'type': 'time_span'}], id='issue115_下午两三点'),
    pytest.param('大年三十的三五天', [{'text': '大年三十', 'offset': [0, 4], 'type': 'time_point'}, {'text': '三五天', 'offset': [5, 8], 'type': 'time_delta'}], id='issue115_大年三十的三五天'),
    pytest.param('最近一两年两三个月', [{'text': '最近一两年', 'offset': [0, 5], 'type': 'time_span'}, {'text': '两三个月', 'offset': [5, 9], 'type': 'time_delta'}], id='issue115_最近一两年两三个月'),
    pytest.param('第三四天一两个小时', [{'text': '一两个小时', 'offset': [4, 9], 'type': 'time_delta'}], id='issue115_第三四天一两个小时'),
    pytest.param('一两天两三个小时后', [{'text': '三个小时后', 'offset': [4, 9], 'type': 'time_point'}], id='issue115_一两天两三个小时后'),
    pytest.param('两三年多以上', [{'text': '三年多', 'offset': [1, 4], 'type': 'time_delta'}], id='issue115_两三年多以上'),
    pytest.param('八九年来到北京', [{'text': '八九年', 'offset': [0, 3], 'type': 'time_point'}], id='issue115_八九年来到'),
    pytest.param('12月月底', [{'text': '12月月底', 'offset': [0, 5], 'type': 'time_span'}], id='12月月底'),
    pytest.param('六月六月中旬这样子', [{'text': '六月中旬', 'offset': [2, 6], 'type': 'time_span'}], id='六月六月中旬'),
    pytest.param('十二月月底', [{'text': '十二月月底', 'offset': [0, 5], 'type': 'time_span'}], id='十二月月底'),
    pytest.param('北京上年末的天气气温是多少？', [{'text': '上年末', 'offset': [2, 5], 'type': 'time_span'}], id='issue209_上年末'),
    pytest.param('帮我查下15点20分到16点30的会议室', [{'text': '15点20分到16点30', 'offset': [4, 16], 'type': 'time_span'}], id='15点20分到16点30'),
    pytest.param('地方驻点8月15号', [{'text': '8月15号', 'offset': [4, 9], 'type': 'time_point'}], id='8月15号'),
    pytest.param('每周二周四上午九点开会', [{'text': '每周二周四上午九点', 'offset': [0, 9], 'type': 'time_period'}], id='issue284_每周二周四上午九点'),
    pytest.param('9月21号下午5点~9月22号上午5点你在干什么', [{'text': '9月21号下午5点~9月22号上午5点', 'offset': [0, 19], 'type': 'time_span'}], id='9月21号下午5点~22号上午5点'),
    pytest.param('本判决于二○二六年三月十四日作出。', [{'text': '二○二六年三月十四日', 'offset': [4, 14], 'type': 'time_point'}], id='二○二六年三月十四日'),
    pytest.param('○ 第一项：三月十四日开庭', [{'text': '三月十四日', 'offset': [6, 11], 'type': 'time_point'}], id='○项目符号不并入时间'),
]

EXTRACT_NEGATIVE_CASES = [
    '身份证号140302197706220124。',
    '这个玩具一点都不好玩。',
    '黎明主演的电影已上映。',
    '一日之计在于晨...',
    '有十分之一的概率，股票赔钱了。',
    '二十一',
    '二十七点三',
    '减八点八',
    '加七点八',
    '0点一',
    '零点一',
    '零点五',
    '二十点六',
    '调高二十四点五度',
    '调高24点5度',
    '升高10点五度',
    '查询202403073计划',
    '最近他很忙。',
    '这个地方离学校最近。',
    '最近',
    '第三四天',
    '一点二三小时',
    '考了七八十分',
    '星期三四天',
    '礼拜五六个小时',
    '三五天以上',
    '初二三天',
    '双十二三天',
    '大年三十三五天',
]

HALF_HOUR_SPAN_CASES = [
    ('今天下午一点半到三点', '今天下午一点半到三点', [0, 10], ['2025-11-19 13:30:00', '2025-11-19 15:00:00']),
    ('今天一点半到三点', '今天一点半到三点', [0, 8], ['2025-11-19 01:30:00', '2025-11-19 03:00:00']),
    ('今天下午一点一刻到三点', '今天下午一点一刻到三点', [0, 11], ['2025-11-19 13:15:00', '2025-11-19 15:00:00']),
    ('帮我查下15点20到16点30的会议室', '15点20到16点30', [4, 15], ['2025-11-19 15:20:00', '2025-11-19 16:30:59']),
]


class TestTimeExtractor:
    @pytest.mark.parametrize('text, expected', EXTRACT_POSITIVE_CASES)
    def test_extract_time(self, text, expected):
        actual = jio.ner.extract_time(text, time_base=FIXED_TIME_BASE, with_parsing=False)
        assert actual == expected, f'\n输入: {text!r}'

    @pytest.mark.parametrize('text', EXTRACT_NEGATIVE_CASES, ids=EXTRACT_NEGATIVE_CASES)
    def test_extract_time_false_positives(self, text):
        actual = jio.ner.extract_time(text, time_base=FIXED_TIME_BASE, with_parsing=False)
        assert actual == [], f'\n输入(不应抽取到时间): {text!r}'

    @pytest.mark.parametrize(
        'text, expected_text, offset, span_time',
        HALF_HOUR_SPAN_CASES,
        ids=[c[0] for c in HALF_HOUR_SPAN_CASES],
    )
    def test_half_hour_span_with_parsing(self, text, expected_text, offset, span_time):
        actual = jio.ner.extract_time(
            text, time_base=[2025, 11, 19, 8, 0, 0], with_parsing=True)
        expected = [{
            'text': expected_text,
            'offset': offset,
            'type': 'time_span',
            'detail': {
                'type': 'time_span',
                'definition': 'accurate',
                'time': span_time,
            },
        }]
        assert actual == expected, f'\n输入: {text!r}'

    def test_recent_month_with_parsing(self):
        text = '请查询最近一个月的天气'
        actual = jio.ner.extract_time(
            text, time_base=FIXED_TIME_BASE, with_parsing=True)
        expected = [{
            'text': '最近一个月',
            'offset': [3, 8],
            'type': 'time_span',
            'detail': jio.parse_time('最近一个月', time_base=FIXED_TIME_BASE),
        }]
        assert actual == expected
