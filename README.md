# Word to vForm

将 Word `docx` 表单文本解析为 vForm3 JSON。

## 功能

- 读取 `docx` 内容，包含段落和表格
- 调用兼容 OpenAI 的大模型抽取表单语义结构
- 渲染为 vForm3 JSON
- 支持代码调用和命令行执行
- 输出过程日志，便于排查问题

当前支持的 vForm 组件类型：

- `static-text`
- `input`
- `textarea`
- `switch`
- `checkbox`
- `date`
- `time`
- `card`

## 项目结构

```text
word_to_vform/
├── main.py              # 核心入口：同时提供 API 和 CLI
├── __init__.py          # 对外导出 convert_docx_to_json 等接口
├── word_reader.py       # 读取 Word 文本
├── prompts.py           # LLM 提示词
├── schemas.py           # 结构化输出 schema
├── renderer.py          # 语义结构转 vForm JSON
├── llm_client.py        # 旧版 LLM 调用封装（当前主流程未使用）
├── input/               # 示例输入目录
└── output/              # 默认输出目录
```

## 安装依赖

在项目目录执行：

```bash
pip install -r requirements.txt
```

## 环境变量配置

在仓库根目录或 `word_to_vform` 目录创建 `.env`：

```env
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://your-openai-compatible-endpoint/v1
LLM_MODEL_NAME=your_model_name
```

说明：

- 支持 `OPENAI_API_KEY`，也支持 `LLM_API_KEY`，优先读取 `OPENAI_API_KEY`
- `LLM_BASE_URL` 可配置为兼容 OpenAI 的服务地址
- 代码里显式传入 `model` 或 `--model` 时，如果 `.env` 中存在 `LLM_MODEL_NAME`，最终会优先使用 `.env` 中的值
- `.env` 会按以下顺序尝试加载：
  - 项目上一级目录的 `.env`
  - `word_to_vform/.env`
  - 当前工作目录下的 `.env`

## API 使用

核心能力统一在 `main.py` 中，同时通过 `word_to_vform/__init__.py` 暴露给外部调用。

### 返回 vForm JSON

```python
from word_to_vform import convert_docx_to_json

vform_json = convert_docx_to_json("/absolute/path/to/your.docx")
print(vform_json)
```

### 返回完整结果

```python
from word_to_vform import convert_docx_to_result

result = convert_docx_to_result("/absolute/path/to/your.docx")

print(result["word_text"])
print(result["semantic_schema"])
print(result["vform_json"])
```

### 可用接口

- `convert_docx_to_json(docx_path: str, model: str = "gpt-5.4") -> dict`
- `convert_docx_to_result(docx_path: str, model: str = "gpt-5.4") -> dict`
- `WordToVFormService`

## 命令行使用

### 基础用法

在 `word_to_vform` 目录执行：

```bash
python main.py sample.docx
```

如果当前目录不是 `word_to_vform`，也可以传相对路径或绝对路径：

```bash
python word_to_vform/main.py word_to_vform/input/sample.docx
```

### 指定输入输出目录

```bash
python main.py sample.docx --input-dir input --output-dir output
```

### 直接输出 JSON 到终端

默认 `--stdout` 输出的是 `vform_json`：

```bash
python main.py sample.docx --stdout
```

如果需要输出完整结果：

```bash
python main.py sample.docx --stdout --full-result
```

### 指定模型

```bash
python main.py sample.docx --model gpt-5.4
```

## 输出结果

默认会在 `output/` 目录生成两个文件：

- `xxx_semantic_schema.json`
- `xxx_vform_output.json`

其中：

- `semantic_schema.json` 是 LLM 抽取出的表单语义结构
- `vform_output.json` 是最终可给 vForm3 使用的 JSON

## 执行流程

程序主流程如下：

1. 加载环境变量
2. 初始化 LLM 客户端
3. 读取 Word 文本
4. 调用 LLM 抽取语义结构
5. 渲染 vForm JSON
6. 写入输出文件

## 常见问题

### 找不到输入文件

报错类似：

```text
未找到输入文件: ...
```

处理方式：

- 确认文件路径是否正确
- 如果只传文件名，确认该文件存在于 `input/` 目录下
- 或直接传绝对路径，例如 `python main.py /abs/path/to/sample.docx`

### 缺少 API Key

报错类似：

```text
缺少 OPENAI_API_KEY 或 LLM_API_KEY，请在 .env 中配置
```

处理方式：

- 检查 `.env` 是否存在
- 检查 `OPENAI_API_KEY` 或 `LLM_API_KEY` 是否已正确配置

### 只生成标题，没有表单字段

通常是语义结构抽取结果不完整，或者 Word 原文本身缺少明确字段信息。

建议先检查生成的 `*_semantic_schema.json`，确认：

- `groups` 是否为空
- 字段 `label` 是否被正确抽取
- 多选项 `options` 是否存在

当前渲染层已兼容：

- 分组名：`groupName` / `name`
- 字段名：`label` / `name`

## 示例

```bash
cd word_to_vform
python main.py sample.docx
python main.py sample.docx --stdout
python main.py sample.docx --stdout --full-result
```
