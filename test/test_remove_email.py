# -*- coding=utf-8 -*-
"""测试清除 email 工具 jio.remove_email"""

import pytest

import jionlp as jio


EMAIL_CASES = [
    pytest.param(
        'Beihang University E-mail 给她打电话啊 Email:  dongrixinyu.89@163.com ， 中国ffewfqr23.f@gmail.com。',
        'Beihang University E-mail 给她打电话啊  ， 中国。',
        id='mixed_chinese_and_multiple_emails',
    ),
    pytest.param(
        'xxx@xxx.COM.................................................',
        '.................................................',
        id='uppercase_domain_with_trailing_dots',
    ),
]


@pytest.mark.parametrize('text, expected', EMAIL_CASES)
def test_remove_email(text, expected):
    actual = jio.remove_email(text, delete_prefix=True)
    assert actual == expected, f'\n输入: {text!r}'
