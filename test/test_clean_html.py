# -*- coding=utf-8 -*-
"""测试 HTML 清洗工具 jio.clean_html"""

import time

import jionlp as jio


class TestCleanHTML:
    def test_removes_menu_and_keeps_body(self):
        html_text = (
            '<div class="article">'
            '<div class="menu">Menu Item</div>'
            '<div id="SIDEBAR">Sidebar</div>'
            '<DIV CLASS="FOOTER">Footer</DIV>'
            '<p>Main Content</p>'
            '</div>'
        )
        content, _ = jio.clean_html(html_text)
        assert 'Menu Item' not in content
        assert 'Sidebar' not in content
        assert 'Footer' not in content
        assert 'Main Content' in content

    def test_removes_nested_sibling_divs_in_menu(self):
        html_text = (
            '<div class="menu">'
            '<div>Item 1</div>'
            '<div>Item 2</div>'
            '</div>'
            '<p>Body Text</p>'
        )
        content, _ = jio.clean_html(html_text)
        assert 'Item 1' not in content
        assert 'Item 2' not in content
        assert 'Body Text' in content

    def test_preserves_unclosed_menu_div(self):
        html_text = '<p>Before</p><div class="menu">Unclosed Content'
        content, _ = jio.clean_html(html_text)
        assert 'Before' in content
        assert 'Unclosed Content' in content

    def test_remove_menu_div_tag_return_signature(self):
        cleaner = jio.rule.CleanHTML()
        cleaned, offset, tuned = cleaner.remove_menu_div_tag(
            '<p>A</p><div class="menu">M</div><p>B</p>'
        )
        assert (cleaned, offset, tuned) == ('<p>A</p><p>B</p>', 8, True)
        cleaned2, offset2, tuned2 = cleaner.remove_menu_div_tag(cleaned)
        assert (cleaned2, offset2, tuned2) == ('<p>A</p><p>B</p>', 0, False)

    def test_linear_scaling_many_menu_divs(self):
        html_text = '<div class="menu">M</div>' * 20000 + '<p>KeepMe</p>'
        start = time.perf_counter()
        content, _ = jio.clean_html(html_text)
        elapsed = time.perf_counter() - start
        assert content.strip() == 'KeepMe'
        assert elapsed < 2.0

    def test_linear_scaling_deeply_nested_divs(self):
        html_text = (
            '<div class="menu">'
            + '<div>' * 5000
            + 'inner'
            + '</div>' * 5001
            + '<p>KeepNested</p>'
        )
        start = time.perf_counter()
        content, _ = jio.clean_html(html_text)
        elapsed = time.perf_counter() - start
        assert content.strip() == 'KeepNested'
        assert elapsed < 2.0
