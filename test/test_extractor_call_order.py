# -*- coding=utf-8 -*-
"""测试 Extractor 各方法的结果不受调用顺序影响"""

import pytest

from jionlp.rule.extractor import Extractor


@pytest.fixture
def extractor():
    return Extractor()


def test_remove_email_prefix_after_extract_email(extractor):
    text = 'E-mail: xiaoli@163.com，谢谢'
    assert extractor.extract_email(text) == ['xiaoli@163.com']
    assert extractor.remove_email(text, delete_prefix=True) == '，谢谢'


def test_remove_phone_number_prefix_after_extract_phone_number(extractor):
    text = '电话：13812345678，谢谢'
    assert extractor.extract_phone_number(text) == ['13812345678']
    assert extractor.remove_phone_number(text, delete_prefix=True) == '，谢谢'


def test_remove_parentheses_after_extract_parentheses(extractor):
    text = '甲（乙）丙[丁]戊'
    assert extractor.remove_parentheses(text) == '甲丙戊'
    assert extractor.extract_parentheses(text, parentheses='[]') == ['[丁]']
    assert extractor.remove_parentheses(text, parentheses='[]') == '甲（乙）丙戊'


def test_extract_parentheses_after_remove_parentheses(extractor):
    text = '甲（乙）丙[丁]戊'
    assert extractor.extract_parentheses(text) == ['（乙）', '[丁]']
    assert extractor.remove_parentheses(text, parentheses='[]') == '甲（乙）丙戊'
    assert extractor.extract_parentheses(text, parentheses='[]') == ['[丁]']
