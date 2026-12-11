# -*- coding=utf-8 -*-
"""测试清除电话号码工具 jio.remove_phone_number"""

import pytest

import jionlp as jio


PHONE_CASES = [
    pytest.param(
        ' 电话：(010)37283893 他手机号多少？18702812943. 还有一个是17209374283    ffewfqr23.f@163.com联系电话： （0351）89082910',
        '  他手机号多少？. 还有一个是    ffewfqr23.f@163.com',
        id='landline_and_mobile_with_prefix',
    ),
]


@pytest.mark.parametrize('text, expected', PHONE_CASES)
def test_remove_phone_number(text, expected):
    actual = jio.remove_phone_number(text, delete_prefix=True)
    assert actual == expected, f'\n输入: {text!r}'
