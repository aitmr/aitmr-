from __future__ import annotations

import json
import sys
from pathlib import Path

from cli import main


def test_cli_single_human_output(monkeypatch, capsys):
    monkeypatch.setattr(
        sys,
        "argv",
        ["cli.py", "https://www.douyin.com/jingxuan?modal_id=7630805802604973321"],
    )

    exit_code = main()
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "提纯成功，共 1 条" in captured.out
    assert "https://www.douyin.com/video/7630805802604973321" in captured.out


def test_cli_batch_json_output(monkeypatch, capsys):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "cli.py",
            "--json",
            "https://www.douyin.com/jingxuan?modal_id=7630805802604973321\n没有链接",
        ],
    )

    exit_code = main()
    captured = capsys.readouterr()

    assert exit_code == 0
    payload = json.loads(captured.out)
    assert payload["mode"] == "batch"
    assert payload["cleaned_urls"] == ["https://www.douyin.com/video/7630805802604973321"]
    assert payload["items"][1]["errors"] == ["未在输入中找到 URL"]


def test_cli_input_file_and_output_file(monkeypatch, tmp_path, capsys):
    input_file = tmp_path / "input.txt"
    output_file = tmp_path / "output.txt"
    input_file.write_text("https://www.douyin.com/jingxuan?modal_id=7630805802604973321", encoding="utf-8")

    monkeypatch.setattr(
        sys,
        "argv",
        ["cli.py", "--input-file", str(input_file), "--output-file", str(output_file)],
    )

    exit_code = main()
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out == ""
    assert output_file.read_text(encoding="utf-8").strip() == (
        "提纯成功，共 1 条\nhttps://www.douyin.com/video/7630805802604973321"
    )

