import ast
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def test_bilingual_model_equations_and_implementation():
    text = (ROOT / "studies/fleet-service/MODEL.md").read_text(encoding="utf-8")
    zh, en = text.split("# Service and cost model for fleet charging facilities")
    equations = r"\$\$\s*(.*?)\s*\$\$"
    original = re.findall(equations, zh, re.S)
    assert original == re.findall(equations, en, re.S)
    assert re.findall(r"\\tag\{(\d+)\}", zh) == [str(i) for i in range(1, len(original)+1)]
    assert original and re.findall(r"\d+(?:\.\d+)?", zh) == re.findall(r"\d+(?:\.\d+)?", en)
    references = r"(src/um_charging/[\w]+\.py)::([\w.]+)"
    cited = re.findall(references, zh)
    assert cited == re.findall(references, en)
    assert len(zh.split("::"))-1 == len(cited) and len(cited) >= len(original)
    for path, symbol in set(cited):
        node = ast.parse((ROOT / path).read_text(encoding="utf-8"))
        for name in symbol.split("."):
            node, = [n for n in node.body if getattr(n, "name", None) == name]
        assert isinstance(node, ast.FunctionDef)
