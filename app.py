from __future__ import annotations

import csv
import io
import json
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components

from src.link_cleaner.service import PurifyBatchResult, PurifyResult, purify_batch, purify_text


st.set_page_config(page_title="链接提纯工具", page_icon="🔗", layout="centered")

st.markdown(
    """
    <style>
      .stApp {
        background:
          radial-gradient(circle at top left, rgba(15, 118, 110, 0.16), transparent 28%),
          radial-gradient(circle at top right, rgba(245, 158, 11, 0.12), transparent 24%),
          linear-gradient(180deg, #f8fbfc 0%, #eef4f6 100%);
      }
      .hero {
        padding: 1.3rem 1.25rem 1.15rem;
        border: 1px solid rgba(15, 23, 42, 0.08);
        border-radius: 22px;
        background: rgba(255, 255, 255, 0.72);
        box-shadow: 0 18px 45px rgba(15, 23, 42, 0.08);
        backdrop-filter: blur(10px);
      }
      .hero-eyebrow {
        display: inline-block;
        font-size: 0.78rem;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #0f766e;
        margin-bottom: 0.45rem;
        font-weight: 700;
      }
      .hero-title {
        font-size: 2.1rem;
        line-height: 1.08;
        color: #0f172a;
        margin: 0;
        font-weight: 800;
      }
      .hero-desc {
        margin-top: 0.55rem;
        color: #475569;
        font-size: 1rem;
        max-width: 56ch;
      }
      .chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 10px;
      }
      .chip {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        border-radius: 999px;
        border: 1px solid rgba(15, 118, 110, 0.16);
        background: rgba(15, 118, 110, 0.06);
        color: #0f766e;
        padding: 6px 10px;
        font-size: 0.82rem;
        font-weight: 700;
      }
      .section-title {
        color: #0f172a;
        font-size: 1.02rem;
        font-weight: 800;
        margin: 0.2rem 0 0.35rem 0;
      }
      .section-note {
        color: #64748b;
        font-size: 0.88rem;
        margin: 0;
      }
      .result-shell {
        padding: 0.72rem;
        border-radius: 18px;
        border: 1px solid rgba(15, 23, 42, 0.08);
        background: white;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.06);
      }
      .result-card {
        border-radius: 16px;
        border: 1px solid rgba(15, 23, 42, 0.08);
        background: linear-gradient(180deg, #ffffff 0%, #fbfdff 100%);
        overflow: hidden;
      }
      .result-card-head {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 12px;
        padding: 0.92rem 1rem 0.72rem;
        border-bottom: 1px solid rgba(15, 23, 42, 0.06);
      }
      .result-card-title {
        color: #0f172a;
        font-size: 1rem;
        font-weight: 800;
        margin: 0;
      }
      .result-card-subtitle {
        color: #64748b;
        font-size: 0.86rem;
        margin-top: 0.15rem;
      }
      .result-metrics {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        justify-content: flex-end;
      }
      .metric-pill {
        padding: 6px 10px;
        border-radius: 999px;
        background: rgba(15, 118, 110, 0.07);
        color: #0f766e;
        border: 1px solid rgba(15, 118, 110, 0.16);
        font-size: 0.8rem;
        font-weight: 700;
      }
      .result-card-body {
        padding: 0.55rem 0.8rem 0.25rem;
      }
      .result-actions {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        padding: 0.15rem 0.8rem 0.95rem;
      }
      .result-actions > div {
        flex: 1 1 160px;
      }
      .stat-box {
        padding: 0.9rem 1rem;
        border-radius: 16px;
        background: rgba(255, 255, 255, 0.78);
        border: 1px solid rgba(15, 23, 42, 0.08);
      }
      .muted-label {
        color: #64748b;
        font-size: 0.82rem;
        margin-bottom: 0.2rem;
      }
      .stat-value {
        color: #0f172a;
        font-size: 1.35rem;
        font-weight: 800;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <div class="hero-eyebrow">Douyin Link Purifier</div>
      <h1 class="hero-title">链接提纯工具</h1>
      <div class="hero-desc">把分享文案、短链、跳转链统一提纯成标准抖音视频链接。支持单条、批量、复制、TXT/CSV 导出和最近记录。</div>
      <div class="chip-row">
        <span class="chip">modal_id</span>
        <span class="chip">短链跳转</span>
        <span class="chip">整段文案提取</span>
        <span class="chip">批量导出</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if "history" not in st.session_state:
    st.session_state.history = []
if "single_input_text" not in st.session_state:
    st.session_state.single_input_text = ""
if "batch_input_text" not in st.session_state:
    st.session_state.batch_input_text = ""


def timestamp_slug() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def render_copy_button(text: str, label: str = "复制结果") -> None:
    js_text = json.dumps(text)
    button_id = f"copy-button-{abs(hash((text, label)))}"
    components.html(
        f"""
        <div style="margin:8px 0 0 0;">
          <button
            id="{button_id}"
            style="
              width:100%;
              background:#0f766e;
              color:white;
              border:none;
              border-radius:12px;
              padding:10px 14px;
              cursor:pointer;
              font-size:14px;
              font-weight:700;
              box-shadow:0 8px 18px rgba(15,118,110,0.22);
            "
            onclick='navigator.clipboard.writeText({js_text}).then(() => {{
              const btn = document.getElementById("{button_id}");
              if (btn) {{ btn.textContent = "已复制"; }}
            }})'
          >{label}</button>
        </div>
        """,
        height=52,
    )


def render_download_button(text: str, filename: str, label: str = "下载结果") -> None:
    st.download_button(
        label=label,
        data=text.encode("utf-8"),
        file_name=filename,
        mime="text/plain; charset=utf-8",
        use_container_width=True,
    )


def render_clear_button() -> None:
    if st.button("清空历史", use_container_width=True):
        st.session_state.history = []
        st.session_state.single_input_text = ""
        st.session_state.batch_input_text = ""
        st.rerun()


def build_csv_export(rows: list[dict[str, str]]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["mode", "line", "source", "cleaned_url", "error"])
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buffer.getvalue()


def export_rows_from_single(result: PurifyResult) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    if result.cleaned_urls:
        for index, url in enumerate(result.cleaned_urls, start=1):
            rows.append(
                {
                    "mode": "单条",
                    "line": str(index),
                    "source": result.input_text,
                    "cleaned_url": url,
                    "error": "",
                }
            )
    else:
        rows.append(
            {
                "mode": "单条",
                "line": "1",
                "source": result.input_text,
                "cleaned_url": "",
                "error": "；".join(result.errors),
            }
        )
    return rows


def export_rows_from_batch(batch_result: PurifyBatchResult) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for line_index, item in enumerate(batch_result.items, start=1):
        if item.cleaned_urls:
            for url in item.cleaned_urls:
                rows.append(
                    {
                        "mode": "批量",
                        "line": str(line_index),
                        "source": item.input_text,
                        "cleaned_url": url,
                        "error": "",
                    }
                )
        else:
            rows.append(
                {
                    "mode": "批量",
                    "line": str(line_index),
                    "source": item.input_text,
                    "cleaned_url": "",
                    "error": "；".join(item.errors),
                }
            )
    return rows


def store_history(mode: str, source_text: str, output_text: str, count: int) -> None:
    st.session_state.history.insert(
        0,
        {
            "mode": mode,
            "input": source_text,
            "output": output_text,
            "count": count,
            "time": datetime.now().strftime("%H:%M:%S"),
        },
    )
    st.session_state.history = st.session_state.history[:10]


def result_panel(
    title: str,
    subtitle: str,
    cleaned_output: str,
    csv_rows: list[dict[str, str]],
    filename_base: str,
    result_count: int,
    source_count: int,
) -> None:
    export_stamp = timestamp_slug()
    st.markdown('<div class="result-shell">', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="result-card">
          <div class="result-card-head">
            <div>
              <div class="result-card-title">{title}</div>
              <div class="result-card-subtitle">{subtitle}</div>
            </div>
            <div class="result-metrics">
              <span class="metric-pill">{result_count} 条结果</span>
              <span class="metric-pill">{source_count} 个来源</span>
            </div>
          </div>
          <div class="result-card-body">
        """,
        unsafe_allow_html=True,
    )
    st.code(cleaned_output, language="text")
    st.markdown('</div>', unsafe_allow_html=True)

    action_left, action_middle, action_right = st.columns(3)
    with action_left:
        render_copy_button(cleaned_output)
    with action_middle:
        render_download_button(cleaned_output, f"{filename_base}_{export_stamp}.txt", "下载 TXT")
    with action_right:
        render_download_button(build_csv_export(csv_rows), f"{filename_base}_{export_stamp}.csv", "下载 CSV")

    st.markdown('</div>', unsafe_allow_html=True)


top_left, top_right = st.columns([2, 1])
with top_left:
    st.caption("页面已按单条 / 批量拆分成页签，结果区会显示统计、复制和导出。")
with top_right:
    render_clear_button()

tabs = st.tabs(["单条提纯", "批量提纯"])

with tabs[0]:
    st.markdown('<p class="section-title">单条提纯</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-note">适合粘贴一个链接、一个分享文案，或者从文案里自动抽取链接。</p>', unsafe_allow_html=True)
    if st.button("填入示例链接", use_container_width=True, key="sample_single"):
        st.session_state.single_input_text = "https://www.douyin.com/jingxuan?modal_id=7630805802604973321"
        st.rerun()

    user_input = st.text_area(
        "输入内容",
        height=220,
        placeholder="https://www.douyin.com/jingxuan?modal_id=7630805802604973321",
        key="single_input_text",
    )
    submit_single = st.button("开始提纯", type="primary", use_container_width=True, key="submit_single")

    if submit_single:
        result = purify_text(user_input)
        cleaned_output = "\n".join(result.cleaned_urls)
        store_history("单条", user_input, cleaned_output, len(result.cleaned_urls))

        if result.cleaned_urls:
            st.success("提纯成功")
            result_panel(
                title="提纯结果",
                subtitle="单条内容提纯后的标准链接输出",
                cleaned_output=cleaned_output,
                csv_rows=export_rows_from_single(result),
                filename_base="douyin_link",
                result_count=len(result.cleaned_urls),
                source_count=len(result.source_urls),
            )
        else:
            st.error("未提取到可用的抖音视频链接")
            for message in result.errors:
                st.write(message)

with tabs[1]:
    st.markdown('<p class="section-title">批量提纯</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-note">每一行单独处理，适合多条文案、评论区摘录或列表式链接。</p>', unsafe_allow_html=True)
    if st.button("填入示例文案", use_container_width=True, key="sample_batch"):
        st.session_state.batch_input_text = (
            "看这个视频\n"
            "https://v.douyin.com/example-short-link/\n"
            "还有一个 https://www.douyin.com/jingxuan?modal_id=7630805802604973321"
        )
        st.rerun()

    batch_input = st.text_area(
        "批量输入",
        height=220,
        placeholder="每一行粘贴一个链接或一段文案",
        key="batch_input_text",
    )
    submit_batch = st.button("开始提纯", type="primary", use_container_width=True, key="submit_batch")

    if submit_batch:
        batch_result = purify_batch(batch_input)
        cleaned_output = "\n".join(batch_result.cleaned_urls)
        store_history("批量", batch_input, cleaned_output, len(batch_result.cleaned_urls))

        if batch_result.cleaned_urls:
            st.success(f"提纯成功，共 {len(batch_result.cleaned_urls)} 条")
            result_panel(
                title="批量结果",
                subtitle="按行提纯后的聚合输出",
                cleaned_output=cleaned_output,
                csv_rows=export_rows_from_batch(batch_result),
                filename_base="douyin_links_batch",
                result_count=len(batch_result.cleaned_urls),
                source_count=len(batch_result.items),
            )
        else:
            st.error("未提取到可用的抖音视频链接")

        if batch_result.errors:
            with st.expander("查看错误详情", expanded=False):
                for message in batch_result.errors:
                    st.write(message)

        if batch_result.items:
            with st.expander("查看逐行结果", expanded=False):
                for index, item in enumerate(batch_result.items, start=1):
                    st.markdown(f"**第 {index} 行**")
                    if item.cleaned_urls:
                        st.code("\n".join(item.cleaned_urls), language="text")
                    else:
                        st.write("未提取到可用链接")
                    if item.errors:
                        for message in item.errors:
                            st.write(message)


if st.session_state.history:
    metric_left, metric_right = st.columns(2)
    with metric_left:
        st.markdown(
            f'<div class="stat-box"><div class="muted-label">最近运行</div><div class="stat-value">{len(st.session_state.history)}</div></div>',
            unsafe_allow_html=True,
        )
    with metric_right:
        last_item = st.session_state.history[0]
        st.markdown(
            f'<div class="stat-box"><div class="muted-label">最近结果数</div><div class="stat-value">{last_item["count"]}</div></div>',
            unsafe_allow_html=True,
        )

    st.subheader("最近记录")
    for index, item in enumerate(st.session_state.history, start=1):
        with st.expander(
            f"{item['mode']} · {item['time']} · 第 {index} 条 · {item['count']} 个结果",
            expanded=index == 1,
        ):
            st.write("输入：")
            st.code(item["input"], language="text")
            st.write("输出：")
            st.code(item["output"] or "无", language="text")
