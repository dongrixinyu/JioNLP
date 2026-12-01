# -*- coding=utf-8 -*-

import time
import unittest

import jionlp as jio


class TestTimeExtractor(unittest.TestCase):
    """ 测试时间解析工具 """

    def test_time_extractor(self):
        """ test jio.ner.extract_time """

        text_string_list = [
            ['大概六天后的3时1刻需要处理东西', [{'text': '六天后的3时1刻', 'offset': [2, 10], 'type': 'time_point'}]],
            ['时间定于2021年4月20日11:00时至2021年4月25日17:00时。', [{'text': '2021年4月20日11:00时至2021年4月25日17:00时', 'offset': [4, 37], 'type': 'time_span'}]],
            ['身份证号140302197706220124。', []],
            ['今年腊月18000吨物品被寄出。', [{'text': '今年腊月', 'offset': [0, 4], 'type': 'time_point'}]],
            ['腊月18，已经过了好几天。', [{'text': '腊月18', 'offset': [0, 4], 'type': 'time_point'}]],
            ['这个玩具一点都不好玩。', []],
            ['黎明主演的电影已上映。', []],
            ['一日之计在于晨...', []],
            ['有十分之一的概率，股票赔钱了。', []],
            ['住在南京网2021-09-21热度 578瞰地', [{'text': '2021-09-21', 'offset': [5, 15], 'type': 'time_point'}]],
            ['根据财税2016 36号文', [{'text': '2016', 'offset': [4, 8], 'type': 'time_span'}]],
            ['他在10月22出生', [{'text': '10月22', 'offset': [2, 7], 'type': 'time_point'}]],
            ['1月3至2月10', [{'text': '1月3至2月10', 'offset': [0, 8], 'type': 'time_span'}]],
            ['二十一', []],
            ['二十七点三', []],
            ['减八点八', []],
            ['加七点八', []],
            ['0点一', []],
            ['零点一', []],
            ['零点五', []],
            ['二十点六', []],
            ['调高二十四点五度', []],
            ['调高24点5度', []],
            ['升高10点五度', []],
            ['查询202403073计划', []],
            ['查询20240307计划', [{'text': '20240307', 'offset': [2, 10], 'type': 'time_point'}]],
            ['是一个十一点的事', [{'text': '十一点', 'offset': [3, 6], 'type': 'time_point'}]],
            ['下下下周一', [{'text': '下下下周一', 'offset': [0, 5], 'type': 'time_point'}]],
            ['上上个月五号', [{'text': '上上个月五号', 'offset': [0, 6], 'type': 'time_point'}]],
            ['下下个季度', [{'text': '下下个季度', 'offset': [0, 5], 'type': 'time_span'}]],
            ['去年年底',[{'text': '去年年底', 'offset': [0, 4], 'type': 'time_span'}]],
            ['12月月底',[{'text': '12月月底', 'offset': [0, 5], 'type': 'time_span'}]],
            ['六月六月中旬这样子',[{'text': '六月中旬', 'offset': [2, 6], 'type': 'time_span'}]],
            ['十二月月底',[{'text': '十二月月底', 'offset': [0, 5], 'type': 'time_span'}]],
            # ['每月月底',[{'text': '每月月底', 'offset': [0, 4], 'type': 'time_period'}]],
            ['北京上年末的天气气温是多少？',[{'text': '上年末', 'offset': [2, 5], 'type': 'time_span'}]],  # issue209
            ['帮我查下15点20分到16点30的会议室', [{'text': '15点20分到16点30', 'offset': [4, 16], 'type': 'time_span'}]],
            ['地方驻点8月15号', [{'text': '8月15号', 'offset': [4, 9], 'type': 'time_point'}]],
            ['9月21号下午5点~9月22号上午5点你在干什么', [{'text': '9月21号下午5点~9月22号上午5点', 'offset': [0, 19], 'type': 'time_span'}]],
        ]

        for item in text_string_list:
            time_res = jio.ner.extract_time(
                item[0], time_base=time.time(), with_parsing=False)
            print(item[0])
            self.assertEqual(time_res, item[1])

    def test_time_extractor_half_hour_span(self):
        """Spans starting with 半/刻/bare minutes should extract as one time_span."""
        cases = [
            ('今天下午一点半到三点', '今天下午一点半到三点', [0, 10],
             ['2025-11-19 13:30:00', '2025-11-19 15:00:00']),
            ('今天一点半到三点', '今天一点半到三点', [0, 8],
             ['2025-11-19 01:30:00', '2025-11-19 03:00:00']),
            ('今天下午一点一刻到三点', '今天下午一点一刻到三点', [0, 11],
             ['2025-11-19 13:15:00', '2025-11-19 15:00:00']),
            ('帮我查下15点20到16点30的会议室', '15点20到16点30', [4, 15],
             ['2025-11-19 15:20:00', '2025-11-19 16:30:59']),
        ]
        for text, expected_text, offset, span_time in cases:
            with self.subTest(text=text):
                result = jio.ner.extract_time(
                    text, time_base=[2025, 11, 19, 8, 0, 0], with_parsing=True)
                self.assertEqual(result, [{
                    'text': expected_text,
                    'offset': offset,
                    'type': 'time_span',
                    'detail': {
                        'type': 'time_span',
                        'definition': 'accurate',
                        'time': span_time,
                    },
                }])


if __name__ == '__main__':

    suite = unittest.TestSuite()
    test_time_extractor = [TestTimeExtractor('test_time_extractor')]
    suite.addTests(test_time_extractor)

    runner = unittest.TextTestRunner(verbosity=1)
    runner.run(suite)

