# -*- coding=utf-8 -*-
"""测试金额解析工具 jio.parse_money"""

import pytest

import jionlp as jio


def _assert_money(text, expected):
    actual = jio.parse_money(text)
    assert actual == expected, f'\n输入: {text!r}'


PURE_NUMERIC_CASES = [
    ('82，225.00元', {'num': '82225.00', 'case': '元', 'definition': 'accurate'}),
    ('25481港元', {'num': '25481.00', 'case': '港元', 'definition': 'accurate'}),
    ('45564.44美元', {'num': '45564.44', 'case': '美元', 'definition': 'accurate'}),
    ('233,333，333,434.344元', {'num': '233333333434.34', 'case': '元', 'definition': 'accurate'}),
]

MIXED_NUMERIC_CHINESE_CASES = [
    ('1.2万元', {'num': '12000.00', 'case': '元', 'definition': 'accurate'}),
    ('1万5千元', {'num': '15000.00', 'case': '元', 'definition': 'accurate'}),
    ('12万3000元', {'num': '123000.00', 'case': '元', 'definition': 'accurate'}),
    ('2亿3千万元', {'num': '230000000.00', 'case': '元', 'definition': 'accurate'}),
    ('3千万亿日元', {'num': '3000000000000000.00', 'case': '日元', 'definition': 'accurate'}),
    ('新台币 177.1 亿元', {'num': '17710000000.00', 'case': '新台币', 'definition': 'accurate'}),
    ('15k左右', {'num': '15000.00', 'case': '元', 'definition': 'blur'}),
    ('30w上下', {'num': '300000.00', 'case': '元', 'definition': 'blur'}),
    ('123元1角1分', {'num': '123.11', 'case': '元', 'definition': 'accurate'}),
    ('100元整', {'num': '100.00', 'case': '元', 'definition': 'accurate'}),
    ('三十１万元', {'num': '310000.00', 'case': '元', 'definition': 'accurate'}),
]

PURE_CHINESE_CASES = [
    ('六十四万零一百四十三元一角七分', {'num': '640143.17', 'case': '元', 'definition': 'accurate'}),
    ('壹万二千三百四十五元', {'num': '12345.00', 'case': '元', 'definition': 'accurate'}),
    ('三百万', {'num': '3000000.00', 'case': '元', 'definition': 'accurate'}),
    ('肆佰叁拾萬', {'num': '4300000.00', 'case': '元', 'definition': 'accurate'}),
    ('肆佰叁拾萬圆整', {'num': '4300000.00', 'case': '元', 'definition': 'accurate'}),
    ('肆佰叁拾萬圆', {'num': '4300000.00', 'case': '元', 'definition': 'accurate'}),
    ('人民币壹拾万元整', {'num': '100000.00', 'case': '元', 'definition': 'accurate'}),
    ('贰万伍仟元整', {'num': '25000.00', 'case': '元', 'definition': 'accurate'}),
    ('伍佰元伍角整', {'num': '500.50', 'case': '元', 'definition': 'accurate'}),
    ('二十五万三千二百泰铢', {'num': '253200.00', 'case': '泰铢', 'definition': 'accurate'}),
    ('两个亿卢布', {'num': '200000000.00', 'case': '卢布', 'definition': 'accurate'}),
    ('十块三毛', {'num': '10.30', 'case': '元', 'definition': 'accurate'}),
    ('一百三十五块六角七分钱', {'num': '135.67', 'case': '元', 'definition': 'accurate'}),
    ('港币两千九百六十元', {'num': '2960.00', 'case': '港元', 'definition': 'accurate'}),
    ('一百二十三元1角1分', {'num': '123.11', 'case': '元', 'definition': 'accurate'}),
    # 特殊纯汉字，两个货币单位
    ('三万元欧元', {'num': '30000.00', 'case': '欧元', 'definition': 'accurate'}),
    ('9000元日币', {'num': '9000.00', 'case': '日元', 'definition': 'accurate'}),
]

MODIFIER_CASES = [
    ('约4.287亿美元', {'num': '428700000.00', 'case': '美元', 'definition': 'blur'}),
    ('近700万元', {'num': '7000000.00', 'case': '元', 'definition': 'blur-'}),
    ('至少九千块钱以上', {'num': '9000.00', 'case': '元', 'definition': 'blur+'}),
    ('不到1.9万台币', {'num': '19000.00', 'case': '新台币', 'definition': 'blur-'}),
    ('小于40万', {'num': '400000.00', 'case': '元', 'definition': 'blur-'}),
    # 修饰辅助信息
    ('50万元（含）以上', {'num': '500000.00', 'case': '元', 'definition': 'blur+'}),
    ('1万(含)-5万元', {'num': ['10000.00', '50000.00'], 'case': '元', 'definition': 'blur'}),
]

BLUR_CASES = [
    ('3000多欧元', {'num': ['3000.00', '4000.00'], 'case': '欧元', 'definition': 'blur'}),
    ('几十万块', {'num': ['100000.00', '1000000.00'], 'case': '元', 'definition': 'blur'}),
    ('人民币数十亿元', {'num': ['1000000000.00', '10000000000.00'], 'case': '元', 'definition': 'blur'}),
    ('数十亿元人民币', {'num': ['1000000000.00', '10000000000.00'], 'case': '元', 'definition': 'blur'}),
    ('十几块钱', {'num': ['10.00', '20.00'], 'case': '元', 'definition': 'blur'}),
    ('大约十多欧元', {'num': ['10.00', '20.00'], 'case': '欧元', 'definition': 'blur'}),
]

RANGE_CASES = [
    ('从8500到3万港元', {'num': ['8500.00', '30000.00'], 'case': '港元', 'definition': 'blur'}),
    ('1万-5万元', {'num': ['10000.00', '50000.00'], 'case': '元', 'definition': 'blur'}),
    ('1万元--5万元', {'num': ['10000.00', '50000.00'], 'case': '元', 'definition': 'blur'}),
    # 字段补全 金额范围
    ('10~15k元', {'num': ['10000.00', '15000.00'], 'case': '元', 'definition': 'blur'}),
    ('2——3万港币', {'num': ['20000.00', '30000.00'], 'case': '港元', 'definition': 'blur'}),
    ('两到三万港元', {'num': ['20000.00', '30000.00'], 'case': '港元', 'definition': 'blur'}),
    ('十八至三十万日元', {'num': ['180000.00', '300000.00'], 'case': '日元', 'definition': 'blur'}),
    ('两到三仟澳元', {'num': ['2000.00', '3000.00'], 'case': '澳元', 'definition': 'blur'}),
    ('两~3百日元', {'num': ['200.00', '300.00'], 'case': '日元', 'definition': 'blur'}),
    ('一百二十到一百五十万元', {'num': ['1200000.00', '1500000.00'], 'case': '元', 'definition': 'blur'}),
    ('一千到两千万元人民币', {'num': ['10000000.00', '20000000.00'], 'case': '元', 'definition': 'blur'}),
    ('七千到九千亿元', {'num': ['700000000000.00', '900000000000.00'], 'case': '元', 'definition': 'blur'}),
    # `八到九百亿泰铢` 存在歧义（八亿 vs 八百亿），默认按八亿解析
    ('八到九百亿泰铢', {'num': ['800000000.00', '90000000000.00'], 'case': '泰铢', 'definition': 'blur'}),
    ('八百到九百亿泰铢', {'num': ['80000000000.00', '90000000000.00'], 'case': '泰铢', 'definition': 'blur'}),
]

CONTINUOUS_CASES = [
    ('八九亿韩元', {'num': ['800000000.00', '900000000.00'], 'case': '韩元', 'definition': 'blur'}),
    ('三五百块', {'num': ['300.00', '500.00'], 'case': '元', 'definition': 'blur'}),
    ('四五千块钱', {'num': ['4000.00', '5000.00'], 'case': '元', 'definition': 'blur'}),
]


class TestMoneyParser:
    @pytest.mark.parametrize('text, expected', PURE_NUMERIC_CASES, ids=[c[0] for c in PURE_NUMERIC_CASES])
    def test_pure_numeric(self, text, expected):
        _assert_money(text, expected)

    @pytest.mark.parametrize('text, expected', MIXED_NUMERIC_CHINESE_CASES, ids=[c[0] for c in MIXED_NUMERIC_CHINESE_CASES])
    def test_mixed_numeric_chinese(self, text, expected):
        _assert_money(text, expected)

    @pytest.mark.parametrize('text, expected', PURE_CHINESE_CASES, ids=[c[0] for c in PURE_CHINESE_CASES])
    def test_pure_chinese(self, text, expected):
        _assert_money(text, expected)

    @pytest.mark.parametrize('text, expected', MODIFIER_CASES, ids=[c[0] for c in MODIFIER_CASES])
    def test_modifiers(self, text, expected):
        _assert_money(text, expected)

    @pytest.mark.parametrize('text, expected', BLUR_CASES, ids=[c[0] for c in BLUR_CASES])
    def test_blur_amount(self, text, expected):
        _assert_money(text, expected)

    @pytest.mark.parametrize('text, expected', RANGE_CASES, ids=[c[0] for c in RANGE_CASES])
    def test_amount_range(self, text, expected):
        _assert_money(text, expected)

    @pytest.mark.parametrize('text, expected', CONTINUOUS_CASES, ids=[c[0] for c in CONTINUOUS_CASES])
    def test_continuous_amount(self, text, expected):
        _assert_money(text, expected)

    @pytest.mark.parametrize('text', ['100元整数', '元整'])
    def test_zheng_suffix_not_overmatched(self, text):
        # 只去掉金额末尾的「整」，不把「整数」等词当作金额
        with pytest.raises(ValueError):
            jio.parse_money(text)
