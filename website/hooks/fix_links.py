"""构建时修正相对链接：目录 -> SKILL.md、子目录 README.md -> 目录首页、demo.html -> 展示页。"""
import posixpath
import re

LINK_RE = re.compile(r"(\[[^\]]*\]\()([^):]+)(\))")


def _url_for(rel, files):
    """按站点根相对路径（无尾斜杠）查找目标页面 URL。"""
    for f in files:
        if f.url.rstrip("/") == rel or f.src_uri.rstrip("/")[:-3] == rel:
            return f.url
    return None


def _rel_url(target_url, page):
    """把目标页面 URL 转为相对当前 HTML 所在目录的链接。"""
    html_dir = posixpath.dirname(page.file.dest_uri)
    return posixpath.relpath(target_url.rstrip("/"), html_dir or ".")


def _rewrite_md_link(match, page, files):
    dest = match.group(2).split("#", 1)[0].strip()
    if not dest:
        return match.group(0)
    src_dir = posixpath.dirname(page.file.src_uri)
    if src_dir == "": src_dir = "skills"
    elif not src_dir.startswith("skills/"): src_dir = "skills/" + src_dir
    resolved = posixpath.normpath(posixpath.join(src_dir, dest))
    if resolved.startswith("../"):
        return match.group(0)

    target = None
    if dest == "demo.html":
        target = _url_for(posixpath.join(src_dir, "demo"), files)
    elif dest.endswith("/"):
        target = _url_for(resolved.rstrip("/") + "/SKILL", files)
    elif resolved.endswith("/README.md"):
        target = _url_for(resolved[: -len("README.md")].rstrip("/"), files)
    elif resolved.endswith("/demo.html"):
        target = _url_for(resolved[: -len("demo.html")].rstrip("/") + "/demo", files)

    if target:
        return match.group(1) + _rel_url(target, page) + "/" + match.group(3)
    return match.group(0)


def on_page_markdown(markdown, page, config, files):
    return LINK_RE.sub(lambda m: _rewrite_md_link(m, page, files), markdown)
