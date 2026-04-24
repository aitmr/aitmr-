from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from .douyin import build_video_url, extract_video_id, is_douyin_url
from .extractor import extract_urls
from .resolver import resolve_url


@dataclass
class PurifyResult:
    input_text: str
    source_urls: List[str] = field(default_factory=list)
    cleaned_urls: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


@dataclass
class PurifyBatchResult:
    input_text: str
    items: List[PurifyResult] = field(default_factory=list)

    @property
    def cleaned_urls(self) -> List[str]:
        cleaned_urls: List[str] = []
        for item in self.items:
            for url in item.cleaned_urls:
                if url not in cleaned_urls:
                    cleaned_urls.append(url)
        return cleaned_urls

    @property
    def errors(self) -> List[str]:
        errors: List[str] = []
        for item in self.items:
            errors.extend(item.errors)
        return errors


def purify_text(text: str) -> PurifyResult:
    source_urls = extract_urls(text)
    source_urls = [url for url in source_urls if is_douyin_url(url)]
    cleaned_urls: List[str] = []
    errors: List[str] = []

    if not source_urls:
        errors.append("未在输入中找到 URL")
        return PurifyResult(input_text=text, source_urls=[], cleaned_urls=[], errors=errors)

    for url in source_urls:
        video_id = extract_video_id(url)
        if video_id:
            cleaned_urls.append(build_video_url(video_id))
            continue

        resolved_url = resolve_url(url)
        video_id = extract_video_id(resolved_url)
        if video_id:
            cleaned_urls.append(build_video_url(video_id))
        else:
            errors.append(f"未能从链接中识别出抖音视频 ID：{url}")

    deduped_cleaned_urls = []
    for url in cleaned_urls:
        if url not in deduped_cleaned_urls:
            deduped_cleaned_urls.append(url)

    return PurifyResult(
        input_text=text,
        source_urls=source_urls,
        cleaned_urls=deduped_cleaned_urls,
        errors=errors,
    )


def purify_batch(text: str) -> PurifyBatchResult:
    items: List[PurifyResult] = []

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        items.append(purify_text(stripped))

    return PurifyBatchResult(input_text=text, items=items)
