# 一键提取链接工具

把分享文案里的抖音链接提纯成标准视频链接，支持命令行与本地网页两种方式。

## 30 秒上手

1. 安装依赖

```bash
pip install -r requirements.txt
```

2. 启动网页端

```bash
streamlit run app.py
```

3. 打开浏览器页面后，粘贴抖音链接并点击“开始提纯”

4. 也可直接用命令行

```bash
.venv/bin/python cli.py "https://www.douyin.com/jingxuan?modal_id=7630805802604973321"
```

## 快速开始

1. 安装依赖

```bash
pip install -r requirements.txt
```

2. 启动网页端

```bash
streamlit run app.py
```

3. 或使用命令行

```bash
.venv/bin/python cli.py "https://www.douyin.com/jingxuan?modal_id=7630805802604973321"
```

## 使用说明书

完整说明请查看：`使用说明书.md`

内容包含：

- 安装与启动步骤
- CLI 全参数与示例
- 网页端功能与操作流程
- 输入输出规则
- 常见问题与排错

## 项目结构

- `app.py`：Streamlit 网页入口
- `cli.py`：命令行入口
- `src/link_cleaner/`：提纯核心逻辑
- `tests/`：测试用例

