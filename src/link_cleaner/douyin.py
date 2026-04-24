from __future__ import annotations

import re
from html import unescape
from typing import Optional
from urllib.parse import parse_qs, urlparse


VIDEO_ID_PATTERN = re.compile(r"/video/(\d{6,})")
VIDEO_ID_QUERY_KEYS = ("modal_id", "aweme_id", "video_id", "item_id", "share_id", "id")
VIDEO_URL_PATTERN = re.compile(r"https?://(?:www\.)?douyin\.com/video/(\d{6,})", re.IGNORECASE)
DOUYIN_HOSTS = {"douyin.com", "www.douyin.com", "v.douyin.com"}


def extract_video_id(url: str) -> Optional[str]:
    if not url:
        return None

    parsed = urlparse(url)

    query = parse_qs(parsed.query)
    for key in VIDEO_ID_QUERY_KEYS:
        value = query.get(key, [None])[0]
        if value and value.isdigit():
            return value

    match = VIDEO_ID_PATTERN.search(parsed.path)
    if match:
        return match.group(1)

    return None


def extract_video_id_from_html(html_text: str) -> Optional[str]:
    if not html_text:
        return None

    for match in VIDEO_URL_PATTERN.finditer(unescape(html_text)):
        return match.group(1)

    return None


def is_douyin_url(url: str) -> bool:
    if not url:
        return False

    parsed = urlparse(url)
    host = parsed.netloc.lower()
    return host in DOUYIN_HOSTS or host.endswith(".douyin.com")


def build_video_url(video_id: str) -> str:
    return f"https://www.douyin.com/video/{video_id}"
