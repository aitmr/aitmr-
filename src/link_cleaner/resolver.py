from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse

import requests

from .douyin import extract_video_id_from_html


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


@dataclass(frozen=True)
class ResolvedURL:
    original_url: str
    final_url: str


def resolve_url(url: str, timeout: float = 10.0) -> str:
    if not url:
        return url

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return url

    session = requests.Session()
    try:
        response = session.head(url, headers=DEFAULT_HEADERS, timeout=timeout, allow_redirects=True)
        if not response.url:
            response = session.get(url, headers=DEFAULT_HEADERS, timeout=timeout, allow_redirects=True, stream=True)
        response.close()
        final_url = response.url or url
        if extract_video_id_from_html(getattr(response, "text", "")):
            return final_url
        return final_url
    except requests.RequestException:
        try:
            response = session.get(url, headers=DEFAULT_HEADERS, timeout=timeout, allow_redirects=True, stream=True)
            final_url = response.url or url
            if extract_video_id_from_html(getattr(response, "text", "")):
                response.close()
                return final_url
            response.close()
            return final_url
        except requests.RequestException:
            return url
