from __future__ import annotations

from src.link_cleaner.douyin import (
    build_video_url,
    extract_video_id,
    extract_video_id_from_html,
    is_douyin_url,
)
from src.link_cleaner.extractor import extract_urls
from src.link_cleaner.service import purify_batch, purify_text


def test_extract_urls_from_text():
    text = "看看这个 https://www.douyin.com/jingxuan?modal_id=7630805802604973321 真的不错"
    assert extract_urls(text) == ["https://www.douyin.com/jingxuan?modal_id=7630805802604973321"]


def test_extract_video_id_from_modal_id_url():
    url = "https://www.douyin.com/jingxuan?modal_id=7630805802604973321"
    assert extract_video_id(url) == "7630805802604973321"


def test_extract_video_id_from_aweme_id_url():
    url = "https://www.douyin.com/share/video/1234567890123456789?aweme_id=1234567890123456789"
    assert extract_video_id(url) == "1234567890123456789"


def test_extract_video_id_from_html():
    html_text = '<meta property="og:url" content="https://www.douyin.com/video/1234567890123456789" />'
    assert extract_video_id_from_html(html_text) == "1234567890123456789"


def test_is_douyin_url():
    assert is_douyin_url("https://v.douyin.com/example/") is True
    assert is_douyin_url("https://www.douyin.com/jingxuan?modal_id=123") is True
    assert is_douyin_url("https://example.com/video/123") is False


def test_build_video_url():
    assert build_video_url("7630805802604973321") == "https://www.douyin.com/video/7630805802604973321"


def test_purify_text_modal_id_direct():
    result = purify_text("https://www.douyin.com/jingxuan?modal_id=7630805802604973321")
    assert result.cleaned_urls == ["https://www.douyin.com/video/7630805802604973321"]
    assert result.errors == []


def test_purify_text_without_url():
    result = purify_text("没有链接")
    assert result.cleaned_urls == []
    assert result.errors == ["未在输入中找到 URL"]


def test_purify_text_ignores_non_douyin_urls():
    result = purify_text("先看这个 https://example.com 再看抖音 https://www.douyin.com/jingxuan?modal_id=7630805802604973321")
    assert result.cleaned_urls == ["https://www.douyin.com/video/7630805802604973321"]
    assert result.errors == []


def test_purify_batch_multiple_lines():
    result = purify_batch(
        "https://www.douyin.com/jingxuan?modal_id=7630805802604973321\n"
        "没有链接\n"
        "https://www.douyin.com/video/7630805802604973322"
    )

    assert result.cleaned_urls == [
        "https://www.douyin.com/video/7630805802604973321",
        "https://www.douyin.com/video/7630805802604973322",
    ]
    assert result.errors == ["未在输入中找到 URL"]
