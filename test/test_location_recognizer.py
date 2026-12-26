import pytest

from jionlp.dictionary.dictionary_loader import world_location_loader
from jionlp.gadget.location_recognizer import LocationRecognizer


@pytest.fixture(scope='module')
def recognizer():
    recognizer = LocationRecognizer()
    recognizer._mapping_world_location(world_location_loader())
    return recognizer


@pytest.mark.parametrize(('query', 'expected'), [
    ('美国', [{'country': '美国', 'city': None}]),
    ('美利坚合众国', [{'country': '美国', 'city': None}]),
    ('纽约', [{'country': '美国', 'city': '纽约'}]),
    ('纽约市', [{'country': '美国', 'city': '纽约'}]),
    ('市纽约市', [{'country': '美国', 'city': '纽约'}]),
    ('新加坡', [{'country': '新加坡', 'city': None},
             {'country': '新加坡', 'city': '新加坡'}]),
    ('新加坡市', [{'country': '新加坡', 'city': '新加坡'}]),
    ('北京', [{'country': '中国', 'city': '北京'}]),
    ('朝阳', []),
    ('', []),
    ('市', []),
])
def test_world_candidates(recognizer, query, expected):
    assert recognizer.get_world_candidates(query) == expected


def test_world_candidates_ambiguous():
    recognizer = LocationRecognizer()
    recognizer._mapping_world_location({
        '洲': {
            '甲': {'full_name': '同名', 'capital': '同名', 'main_city': ['同名']},
            '乙': {'full_name': '乙国', 'capital': '同名'},
            '丙': {'full_name': '同名', 'capital': '另城'},
        }
    })
    assert recognizer.get_world_candidates('同名') == [
        {'country': '甲', 'city': None},
        {'country': '甲', 'city': '同名'},
        {'country': '乙', 'city': '同名'},
        {'country': '丙', 'city': None},
    ]
    assert recognizer.get_world_candidates('同名市') == [
        {'country': '甲', 'city': '同名'},
        {'country': '乙', 'city': '同名'},
    ]


def test_world_candidates_fresh_result(recognizer):
    result = recognizer.get_world_candidates('纽约')
    result[0]['city'] = '其他'
    assert recognizer.get_world_candidates('纽约') == [
        {'country': '美国', 'city': '纽约'}
    ]


def test_world_candidates_remapping():
    recognizer = LocationRecognizer()
    recognizer._mapping_world_location({'洲': {'甲': {'full_name': '甲国', 'capital': '甲城'}}})
    assert recognizer.get_world_candidates('甲城') == [{'country': '甲', 'city': '甲城'}]
    recognizer._mapping_world_location({'洲': {'乙': {'full_name': '乙国', 'capital': '乙城'}}})
    assert recognizer.get_world_candidates('甲城') == []
    assert recognizer.get_world_candidates('乙城') == [{'country': '乙', 'city': '乙城'}]


def test_world_candidates_replaced_map():
    recognizer = LocationRecognizer()
    recognizer._mapping_world_location({'洲': {'甲': {'full_name': '甲国', 'capital': '甲城'}}})
    # A map replacement must not reuse the previous map's row indices.
    recognizer.world_administrative_map_list = [[['乙', '乙国'], '乙城']]
    assert recognizer.get_world_candidates('甲城') == []
    assert recognizer.get_world_candidates('乙城') == [{'country': '乙', 'city': '乙城'}]
