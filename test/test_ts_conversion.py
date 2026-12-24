# -*- coding=utf-8 -*-
"""测试繁简体转换工具 jio.tra2sim、jio.sim2tra"""

import pytest

import jionlp as jio


class TestTSConversion:
    def test_char_mode(self):
        assert jio.tra2sim('今天天氣好晴朗', mode='char') == '今天天气好晴朗'
        assert jio.sim2tra('今天天气好晴朗', mode='char') == '今天天氣好晴朗'

    def test_word_mode(self):
        assert jio.tra2sim('想喫速食麵', mode='word') == '想吃方便面'
        assert jio.sim2tra('想吃方便面', mode='word') == '想喫速食麵'

    @pytest.mark.parametrize('text, expected', [
        ('我的U盘', '我的隨身碟'),
        ('我的u盘', '我的隨身碟'),
        ('今晚看FIFA世界杯', '今晚看世足'),
        ('今晚看fifa世界杯', '今晚看世足'),
    ])
    def test_sim2tra_word_with_letters(self, text, expected):
        # 词典中包含字母的词汇，不区分大小写
        assert jio.sim2tra(text, mode='word') == expected

    @pytest.mark.parametrize('text, expected', [
        ('這個原po很有趣', '这个楼主很有趣'),
        ('這個原PO很有趣', '这个楼主很有趣'),
    ])
    def test_tra2sim_word_with_letters(self, text, expected):
        assert jio.tra2sim(text, mode='word') == expected
