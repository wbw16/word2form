import argparse
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI

try:
    from .prompts import STAGE1_SYSTEM_PROMPT, build_stage1_user_prompt
    from .renderer import render_vform_from_semantic
    from .schemas import STAGE1_JSON_SCHEMA
    from .word_reader import read_docx_text
except ImportError:
    from prompts import STAGE1_SYSTEM_PROMPT, build_stage1_user_prompt
    from renderer import render_vform_from_semantic
    from schemas import STAGE1_JSON_SCHEMA
    from word_reader import read_docx_text


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


def _load_project_env() -> None:
    current_dir = Path(__file__).resolve().parent
    load_dotenv(current_dir.parent / ".env")
    load_dotenv(current_dir / ".env")
    load_dotenv()


def _resolve_docx_path(docx_path: str) -> Path:
    resolved_path = Path(docx_path).expanduser().resolve()
    if not resolved_path.exists():
        raise FileNotFoundError(f"未找到 docx 文件: {resolved_path}")
    return resolved_path


class WordToVFormService:
    def __init__(self, model: str = "gpt-5.4") -> None:
        logger.info("步骤1/5：加载环境变量")
        _load_project_env()

        api_key = os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY")
        base_url = os.getenv("LLM_BASE_URL")

        if not api_key:
            raise ValueError("缺少 OPENAI_API_KEY 或 LLM_API_KEY，请在 .env 中配置")

        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = os.getenv("LLM_MODEL_NAME") or model
        logger.info("步骤2/5：初始化 LLM 客户端完成，模型=%s", self.model)

    def extract_semantic_schema(self, word_text: str) -> Dict[str, Any]:
        logger.info("步骤3/5：调用 LLM 抽取语义结构")
        response = self.client.responses.create(
            model=self.model,
            instructions=STAGE1_SYSTEM_PROMPT,
            input=build_stage1_user_prompt(word_text),
            text={
                "format": {
                    "type": "json_schema",
                    "name": STAGE1_JSON_SCHEMA["name"],
                    "strict": True,
                    "schema": STAGE1_JSON_SCHEMA["schema"],
                }
            },
        )
        result = json.loads(response.output_text)
        logger.info("步骤3/5：语义结构抽取完成")
        return result

    def convert_docx_to_vform(self, docx_path: str) -> Dict[str, Any]:
        logger.info("步骤2.5/5：读取 Word 文件 -> %s", docx_path)
        word_text = read_docx_text(docx_path)
        logger.info("步骤2.5/5：Word 文本读取完成，字符数=%d", len(word_text))
        semantic_schema = self.extract_semantic_schema(word_text)
        logger.info("步骤4/5：渲染 vForm JSON")
        vform_json = render_vform_from_semantic(semantic_schema)
        logger.info("步骤4/5：vForm 渲染完成")
        return {
            "word_text": word_text,
            "semantic_schema": semantic_schema,
            "vform_json": vform_json,
        }


def convert_docx_to_result(docx_path: str, model: str = "gpt-5.4") -> Dict[str, Any]:
    input_docx = _resolve_docx_path(docx_path)
    service = WordToVFormService(model=model)
    return service.convert_docx_to_vform(str(input_docx))


def convert_docx_to_json(docx_path: str, model: str = "gpt-5.4") -> Dict[str, Any]:
    result = convert_docx_to_result(docx_path=docx_path, model=model)
    return result["vform_json"]


def save_json(data: Dict[str, Any], output_path: str) -> None:
    logger.info("步骤5/5：写入文件 -> %s", output_path)
    Path(output_path).write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="将 Word(.docx) 转换为 vForm JSON")
    parser.add_argument(
        "docx_file",
        help="待解析的 docx 文件名或路径，例如: sample.docx",
    )
    parser.add_argument(
        "--input-dir",
        default="input",
        help="输入目录（默认: input）",
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="输出目录（默认: output）",
    )
    parser.add_argument(
        "--model",
        default="gpt-5.4",
        help="模型名（若 .env 配置了 LLM_MODEL_NAME，则优先使用 .env）",
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="将结果打印到终端；默认打印 vForm JSON",
    )
    parser.add_argument(
        "--full-result",
        action="store_true",
        help="配合 --stdout 使用，输出完整结果，包含 word_text、semantic_schema、vform_json",
    )
    return parser.parse_args()


def resolve_input_docx(input_dir: Path, docx_file: str) -> Path:
    candidate = Path(docx_file)
    if candidate.is_absolute():
        return candidate
    if candidate.exists():
        return candidate.resolve()
    return (input_dir / candidate).resolve()


def main() -> None:
    try:
        args = parse_args()
        logger.info("开始执行 Word -> vForm 转换流程")

        base_dir = Path(__file__).resolve().parent
        input_dir = (base_dir / args.input_dir).resolve()
        output_dir = (base_dir / args.output_dir).resolve()
        input_dir.mkdir(parents=True, exist_ok=True)
        output_dir.mkdir(parents=True, exist_ok=True)

        input_docx = resolve_input_docx(input_dir, args.docx_file)

        if not input_docx.exists():
            docx_files = sorted(input_dir.glob("*.docx"))
            available = "\n".join(f"- {file.name}" for file in docx_files) or "- (暂无 .docx 文件)"
            raise FileNotFoundError(
                f"未找到输入文件: {input_docx}\n"
                f"请把文件放到目录: {input_dir}\n"
                f"可用文件:\n{available}"
            )

        stem = input_docx.stem
        output_semantic = output_dir / f"{stem}_semantic_schema.json"
        output_vform = output_dir / f"{stem}_vform_output.json"

        result = convert_docx_to_result(str(input_docx), model=args.model)

        save_json(result["semantic_schema"], str(output_semantic))
        save_json(result["vform_json"], str(output_vform))

        logger.info("流程完成：已生成语义结构 -> %s", output_semantic)
        logger.info("流程完成：已生成 vForm3 JSON -> %s", output_vform)

        if args.stdout:
            stdout_data = result if args.full_result else result["vform_json"]
            print(json.dumps(stdout_data, ensure_ascii=False, indent=2))
    except Exception:
        logger.exception("流程失败")
        raise


if __name__ == "__main__":
    main()
