"""构建前把 skills/ 与根 README、LICENSE 同步到 website/docs/。

用法：在 website/ 下执行 `python hooks/sync_docs.py && mkdocs build --strict`。
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "website" / "docs"


def sync():
    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir(parents=True)
    shutil.copy2(ROOT / "README.md", DOCS / "README.md")
    shutil.copy2(ROOT / "LICENSE", DOCS / "LICENSE")
    shutil.copytree(ROOT / "skills", DOCS / "skills")


if __name__ == "__main__":
    sync()
