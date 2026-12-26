import pytest

import jionlp as jio


TIME_BASE = [2024, 4, 16, 0, 0, 0]


@pytest.mark.parametrize(('formal', 'ordinary'), [
    ('壹', '一'), ('贰', '二'), ('叁', '三'), ('肆', '四'), ('伍', '五'),
    ('陆', '六'), ('柒', '七'), ('捌', '八'), ('玖', '九'), ('拾', '十'),
    ('壹拾', '十'), ('拾壹', '十一'), ('壹拾壹', '十一'),
    ('拾贰', '十二'), ('壹拾贰', '十二'),
])
def test_formal_calendar_month(formal, ordinary):
    assert jio.parse_time(formal + '月', time_base=TIME_BASE, strict=True) == \
        jio.parse_time(ordinary + '月', time_base=TIME_BASE, strict=True)


@pytest.mark.parametrize(('formal', 'ordinary'), [
    ('2024年叁月', '2024年三月'),
    ('叁月十四日', '三月十四日'),
    ('叁月份', '三月份'),
    ('今年叁月', '今年三月'),
    ('叁月到五月', '三月到五月'),
    ('农历叁月初一', '农历三月初一'),
    ('每年壹拾贰月', '每年十二月'),
    ('叁月内', '三月内'),
])
def test_formal_month_in_date(formal, ordinary):
    for strict in (False, True):
        assert jio.parse_time(formal, time_base=TIME_BASE, strict=strict) == \
            jio.parse_time(ordinary, time_base=TIME_BASE, strict=strict)


@pytest.mark.parametrize('text', ['拾叁月', '壹拾叁月', '叁拾月', '叁个月'])
def test_invalid_or_duration_not_calendar_month(text):
    with pytest.raises(ValueError):
        jio.parse_time(text, time_base=TIME_BASE, strict=True)


def test_formal_month_extraction_offsets():
    text = '合同叁月十四日生效。'
    result = jio.ner.extract_time(text, time_base=TIME_BASE)
    assert result == [{
        'text': '叁月十四日',
        'offset': [2, 7],
        'type': 'time_point',
        'detail': {'type': 'time_point', 'definition': 'accurate',
                   'time': ['2024-03-14 00:00:00', '2024-03-14 23:59:59']}
    }]


def test_formal_amount_is_not_month():
    assert jio.ner.extract_time('人民币叁佰元整。', time_base=TIME_BASE) == []

def test_standalone_formal_three_preserves_duration():
    assert jio.parse_time('叁月', time_base=TIME_BASE, strict=True) == {
        'type': 'time_delta', 'definition': 'accurate', 'time': {'month': 3.0}
    }


def test_formal_month_length_reduction_preserves_original_offset():
    text = '验收于壹拾贰月一日。'
    assert jio.ner.extract_time(text, time_base=TIME_BASE) == [{
        'text': '壹拾贰月一日', 'offset': [3, 9], 'type': 'time_point',
        'detail': {'type': 'time_point', 'definition': 'accurate',
                   'time': ['2024-12-01 00:00:00', '2024-12-01 23:59:59']}
    }]


@pytest.mark.parametrize('text', ['拾叁月', '壹拾叁月', '十叁月', '一叁月',
                                  '12叁月', '壹叁月', '零叁月', '叁拾月',
                                  '壹億叁月', '壹亿叁月', '壹兆叁月', '零壹月'])
def test_invalid_month_not_extracted_from_suffix(text):
    with pytest.raises(ValueError):
        jio.parse_time(text, time_base=TIME_BASE, strict=True)
    assert jio.ner.extract_time(text, time_base=TIME_BASE) == []
