from __future__ import annotations

import re
from typing import List


URL_PATTERN = re.compile(r"https?://[^\s<>'\"）)】】]+", re.IGNORECASE)


def extract_urls(text: str) -> List[str]:
    if not text:
        return []

    urls = []
    for match in URL_PATTERN.findall(text):
        cleaned = match.rstrip(".,;!?")
        if cleaned not in urls:
            urls.append(cleaned)
    return urls
