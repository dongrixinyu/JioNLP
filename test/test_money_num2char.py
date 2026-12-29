# -*- coding=utf-8 -*-
"""测试数字金额转汉字工具 jio.money_num2char"""

import pytest

import jionlp as jio


ZERO_GROUP_CASES = [
    pytest.param(100000000, 'sim', '一亿', id='yi'),
    pytest.param(100000001, 'sim', '一亿零一', id='yi_and_one'),
    pytest.param(200000500, 'sim', '二亿零五百', id='yi_and_hundreds'),
    pytest.param(100005000, 'sim', '一亿零五千', id='yi_and_thousands'),
    pytest.param(1000000000, 'sim', '十亿', id='ten_yi'),
    pytest.param('100000000.50', 'sim', '一亿点五零', id='yi_with_decimals'),
    pytest.param(100000000, 'tra', '壹亿', id='tra_yi'),
    pytest.param(100005000, 'tra', '壹亿零伍仟', id='tra_yi_and_thousands'),
    pytest.param('00001234', 'sim', '一千二百三十四', id='leading_zero_group'),
]

SIGNED_CASES = [
    pytest.param(-3, 'sim', '负三', id='negative_int'),
    pytest.param('-3', 'tra', '負叁', id='negative_int_string'),
    pytest.param(-3.5, 'sim', '负三点五', id='negative_float'),
    pytest.param('-1,250.30', 'tra', '負壹仟贰佰伍拾點叁零', id='negative_grouped'),
    pytest.param(-0.01, 'tra', '負零點零壹', id='negative_fraction'),
    pytest.param('-3.00', 'sim', '负三', id='negative_whole_amount'),
    pytest.param('-0', 'sim', '零', id='negative_zero'),
    pytest.param('-0.001', 'tra', '零', id='truncated_to_zero'),
]

OTHER_CASES = [
    pytest.param(100010000, 'sim', '一亿零一万', id='yi_and_wan'),
    pytest.param(105000, 'sim', '十万五千', id='wan_and_thousands'),
    pytest.param(0, 'sim', '零', id='zero'),
    pytest.param('0000', 'sim', '零', id='zero_string'),
    pytest.param(120402810.03, 'tra', '壹亿贰仟零肆拾萬贰仟捌佰壹拾點零叁',
                 id='docstring_tra'),
    pytest.param('38,009.0', 'sim', '三万八千零九', id='docstring_sim'),
]


@pytest.mark.parametrize(
    'num, sim_or_tra, expected', ZERO_GROUP_CASES + SIGNED_CASES + OTHER_CASES)
def test_money_num2char(num, sim_or_tra, expected):
    assert jio.money_num2char(num, sim_or_tra=sim_or_tra) == expected


@pytest.mark.parametrize(
    'num', [100000000, 100000001, 200000500, 100005000, 1000000000])
def test_money_num2char_round_trip(num):
    text = jio.money_num2char(num, sim_or_tra='sim') + '元'
    assert float(jio.parse_money(text)['num']) == num
