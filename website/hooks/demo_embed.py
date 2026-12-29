"""构建时把 demo.html 包装为站内 iframe 展示页，原始 demo 另存为 demo.raw.html。"""
import shutil
from pathlib import Path

from mkdocs.structure.files import File


def on_files(files, config):
    for file in list(files):
        if not file.src_uri.endswith("demo.html"):
            continue
        src = Path(config.docs_dir) / file.src_uri
        raw = src.with_name("demo.raw.html")
        shutil.copyfile(src, raw)
        files.append(
            File(
                raw.relative_to(config.docs_dir).as_posix(),
                config.docs_dir,
                config.site_dir,
                config.use_directory_urls,
            )
        )
        # 同名占位 Markdown：MkDocs 生成 <dir>/demo/index.html，由 overrides/main.html 嵌入 iframe
        placeholder = src.parent / "demo.md"
        placeholder.write_text(
            "# Demo 预览\n\n交互示意页，详见下方 iframe。\n", encoding="utf-8"
        )
        files.remove(file)
        files.append(
            File(
                placeholder.relative_to(config.docs_dir).as_posix(),
                config.docs_dir,
                config.site_dir,
                config.use_directory_urls,
            )
        )
    return files


def on_page_markdown(markdown, page, config, files):
    # 文档中的 demo.html 链接改为 iframe 展示页 URL
    return markdown.replace("demo.html", "demo/")


def on_post_build(config):
    for p in Path(config.docs_dir).rglob("demo.raw.html"):
        p.unlink()
    for p in Path(config.docs_dir).rglob("demo.md"):
        p.unlink()
