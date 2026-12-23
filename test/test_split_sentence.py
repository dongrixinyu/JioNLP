# -*- coding=utf-8 -*-
"""测试分句时引号与句末标点的位置。"""

import pytest

import jionlp as jio


@pytest.mark.parametrize('criterion', ['coarse', 'fine'])
@pytest.mark.parametrize('text, expected', [
    ('他说‘好了。’然后走了。', ['他说‘好了。’', '然后走了。']),
    ('他说“好了。”然后走了。', ['他说“好了。”', '然后走了。']),
    ('把‘你好’写下来。', ['把‘你好’写下来。']),
    ('It’s fine。下一句。', ['It’s fine。', '下一句。']),
])
def test_split_sentence_quotes(criterion, text, expected):
    assert jio.split_sentence(text, criterion=criterion) == expected
