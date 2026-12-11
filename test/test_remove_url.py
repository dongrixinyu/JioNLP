# -*- coding=utf-8 -*-
"""测试清除 URL 工具 jio.remove_url"""

import pytest

import jionlp as jio


URL_CASES = [
    pytest.param(
        '抖音知识分享 https://v.douyin.com/RtKFFah/ 复制Ci鏈接，打开Dou音搜索，直接观看視頻',
        '抖音知识分享  复制Ci鏈接，打开Dou音搜索，直接观看視頻',
        id='url_surrounded_by_spaces',
    ),
    pytest.param(
        '抖音知识分享https://v.douyin.com/RtKFFah/复制Ci鏈接，打开Dou音搜索，直接观看視頻',
        '抖音知识分享复制Ci鏈接，打开Dou音搜索，直接观看視頻',
        id='url_adjacent_to_chinese',
    ),
    pytest.param(
        '这是一个链接https://fb.watch/o2JPlWrxYr/?mibextid=cr9u03"',
        '这是一个链接"',
        id='url_with_query_and_trailing_quote',
    ),
    pytest.param(
        'Criticism, contention, and conversation about books and the writing life, from https://t.co/79xml0B0zf.',
        'Criticism, contention, and conversation about books and the writing life, from .',
        id='english_sentence_with_trailing_period',
    ),
]


@pytest.mark.parametrize('text, expected', URL_CASES)
def test_remove_url(text, expected):
    actual = jio.remove_url(text)
    assert actual == expected, f'\n输入: {text!r}'
