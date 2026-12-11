# -*- coding=utf-8 -*-
"""测试成语接龙工具 jio.idiom_solitaire"""

import pytest

import jionlp as jio


class TestIdiomSolitaire:
    def test_valid_idiom_matches_tail_char(self):
        result = jio.idiom_solitaire('道阻且长', same_pinyin=False, same_tone=True)
        assert result and result[0] == '长', f'期望以"长"开头，实际返回: {result!r}'

    def test_empty_input_returns_empty(self):
        result = jio.idiom_solitaire('', same_pinyin=False, same_tone=True)
        assert result == ''
