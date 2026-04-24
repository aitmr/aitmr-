# 一键提取链接工具

把分享文案里的抖音链接提纯成标准视频链接。

## 功能

- 支持从整段文本中提取链接
- 支持 `modal_id`、`aweme_id` 和常见视频页参数
- 支持短链接和跳转链接解析
- 支持 CLI 和本地网页两种入口
- 支持单条 / 批量页签
- 支持复制结果、TXT 导出、CSV 导出和最近记录回看

## 安装

```bash
pip install -r requirements.txt
```

## CLI

```bash
python cli.py "https://www.douyin.com/jingxuan?modal_id=7630805802604973321"
```

也可以从标准输入读取整段文案：

```bash
echo "分享文案里的链接..." | python cli.py
```

## 网页版

```bash
streamlit run app.py
```

网页端默认提供两个页签：

- 单条提纯：适合一个链接或一段文案
- 批量提纯：适合按行处理多条内容

## 输出规则

输入示例：

```text
https://www.douyin.com/jingxuan?modal_id=7630805802604973321
```

输出示例：

```text
https://www.douyin.com/video/7630805802604973321
```

## 说明

- 工具优先提取文本中的所有 URL，再逐个做抖音视频链接识别。
- 如果短链最终重定向不到视频页，会返回明确错误信息。
- 导出的 TXT / CSV 文件名会带时间戳，方便区分多次运行结果。

## 项目结构

- `app.py`：Streamlit 网页入口
- `cli.py`：命令行入口
- `src/link_cleaner/`：提纯核心逻辑
- `tests/`：核心行为测试
