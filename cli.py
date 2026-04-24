from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from src.link_cleaner.service import PurifyBatchResult, PurifyResult, purify_batch, purify_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="提纯抖音链接，输出标准视频链接")
    parser.add_argument("text", nargs="?", help="待提纯的链接或整段文案")
    parser.add_argument("--input-file", help="从文件读取输入内容")
    parser.add_argument("--output-file", help="把结果写入文件，而不是输出到终端")
    parser.add_argument("--batch", action="store_true", help="按行批量处理输入")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出结果")
    return parser


def read_input_text(args: argparse.Namespace, parser: argparse.ArgumentParser) -> str:
    if args.text and args.input_file:
        parser.error("text 参数和 --input-file 只能二选一")

    if args.input_file:
        input_path = Path(args.input_file).expanduser()
        if not input_path.exists() or not input_path.is_file():
            parser.error(f"找不到输入文件: {input_path}")
        return input_path.read_text(encoding="utf-8").strip()

    input_text = args.text
    if input_text is None:
        if sys.stdin.isatty():
            parser.error("请传入文本，或通过标准输入提供内容")
        input_text = sys.stdin.read().strip()
    return input_text


def should_use_batch_mode(input_text: str, forced_batch: bool) -> bool:
    return forced_batch or "\n" in input_text


def emit_json_single(result: PurifyResult) -> None:
    print(json.dumps(build_json_single(result), ensure_ascii=False, indent=2))


def emit_json_batch(result: PurifyBatchResult) -> None:
    print(json.dumps(build_json_batch(result), ensure_ascii=False, indent=2))


def build_json_single(result: PurifyResult) -> dict[str, object]:
    return {
        "mode": "single",
        "input_text": result.input_text,
        "source_urls": result.source_urls,
        "cleaned_urls": result.cleaned_urls,
        "errors": result.errors,
    }


def build_json_batch(result: PurifyBatchResult) -> dict[str, object]:
    return {
        "mode": "batch",
        "input_text": result.input_text,
        "cleaned_urls": result.cleaned_urls,
        "errors": result.errors,
        "items": [
            {
                "input_text": item.input_text,
                "source_urls": item.source_urls,
                "cleaned_urls": item.cleaned_urls,
                "errors": item.errors,
            }
            for item in result.items
        ],
    }


def emit_human_single(result: PurifyResult) -> int:
    if result.cleaned_urls:
        print(f"提纯成功，共 {len(result.cleaned_urls)} 条")
        for url in result.cleaned_urls:
            print(url)
        return 0

    print("未提取到可用的抖音视频链接", file=sys.stderr)
    for message in result.errors:
        print(message, file=sys.stderr)
    return 1


def emit_human_batch(result: PurifyBatchResult) -> int:
    print(f"批量处理 {len(result.items)} 行")
    if result.cleaned_urls:
        print(f"成功提纯 {len(result.cleaned_urls)} 条")
        for url in result.cleaned_urls:
            print(url)
    else:
        print("未提取到可用的抖音视频链接", file=sys.stderr)

    if result.errors:
        print("", file=sys.stderr)
        print("错误详情：", file=sys.stderr)
        for message in result.errors:
            print(message, file=sys.stderr)

    for index, item in enumerate(result.items, start=1):
        if item.cleaned_urls:
            continue
        print(f"第 {index} 行未识别到可用抖音链接", file=sys.stderr)

    return 0 if result.cleaned_urls else 1


def write_output_file(path_value: str, content: str) -> None:
    output_path = Path(path_value).expanduser()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


def serialize_single_result(result: PurifyResult, as_json: bool) -> str:
    if as_json:
        return json.dumps(build_json_single(result), ensure_ascii=False, indent=2)

    lines = [f"提纯成功，共 {len(result.cleaned_urls)} 条"] if result.cleaned_urls else ["未提取到可用的抖音视频链接"]
    lines.extend(result.cleaned_urls)
    if not result.cleaned_urls:
        lines.extend(result.errors)
    return "\n".join(lines)


def serialize_batch_result(result: PurifyBatchResult, as_json: bool) -> str:
    if as_json:
        return json.dumps(build_json_batch(result), ensure_ascii=False, indent=2)

    lines = [f"批量处理 {len(result.items)} 行"]
    if result.cleaned_urls:
        lines.append(f"成功提纯 {len(result.cleaned_urls)} 条")
        lines.extend(result.cleaned_urls)
    else:
        lines.append("未提取到可用的抖音视频链接")
    if result.errors:
        lines.append("")
        lines.append("错误详情：")
        lines.extend(result.errors)
    return "\n".join(lines)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    input_text = read_input_text(args, parser)
    use_batch = should_use_batch_mode(input_text, args.batch)

    if use_batch:
        result = purify_batch(input_text)
        if args.json:
            emit_json_batch(result)
            if args.output_file:
                write_output_file(args.output_file, serialize_batch_result(result, True))
            return 0 if result.cleaned_urls else 1

        if args.output_file:
            write_output_file(args.output_file, serialize_batch_result(result, False))
            return 0 if result.cleaned_urls else 1

        return emit_human_batch(result)

    result = purify_text(input_text)
    if args.json:
        emit_json_single(result)
        if args.output_file:
            write_output_file(args.output_file, serialize_single_result(result, True))
        return 0 if result.cleaned_urls else 1

    if args.output_file:
        write_output_file(args.output_file, serialize_single_result(result, False))
        return 0 if result.cleaned_urls else 1

    return emit_human_single(result)


if __name__ == "__main__":
    raise SystemExit(main())
