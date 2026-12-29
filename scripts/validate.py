"""Validate skill metadata, evaluation records and Markdown links."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import unquote, urldefrag, urlsplit
from urllib.request import Request, urlopen

from markdown_it import MarkdownIt
import yaml

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN = MarkdownIt().enable("table")
SHEETSDATA = "https://sheetsdata.com"


def skill_body(path, text):
    match = re.match(r"\A---\n(.*?)\n---\n(.+)\Z", text, re.S)
    if not match or not match[2].strip():
        raise ValueError("expected YAML frontmatter and skill instructions")
    fields = yaml.safe_load(match[1])
    if not isinstance(fields, dict):
        raise ValueError("expected a YAML mapping")
    name = fields.get("name")
    if (name != path.parent.name or len(name) > 64
            or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name)):
        raise ValueError("invalid name or directory mismatch")
    description = fields.get("description")
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        raise ValueError("description must have 1–1024 characters")
    if "\n## Sources\n" not in match[2]:
        raise ValueError("missing Sources section")
    return match[2]


def check_evals(name):
    root = ROOT / "evals"
    prompts = (root / "prompts" / name).read_text(encoding="utf-8").splitlines()
    if not 2 <= len(prompts) <= 3 or not all(line.strip() for line in prompts):
        raise ValueError("expected two or three prompts, one per line")
    for folder in ("expected", "baseline", "with"):
        path = root / folder / f"{name}.md"
        parts = re.split(r"^## (\d+)\n", path.read_text(encoding="utf-8"), flags=re.M)
        if (parts[1::2] != [str(i + 1) for i in range(len(prompts))]
                or not all(answer.strip() for answer in parts[2::2])):
            raise ValueError(f"missing or misnumbered cases in {path.relative_to(ROOT)}")
    return len(prompts)


def links(text, *, skill=False):
    env = {}
    targets = set()
    for block in MARKDOWN.parse(text, env):
        for token in block.children or []:
            if token.type == "link_open":
                targets.add(token.attrGet("href"))
            elif token.type == "image":
                targets.add(token.attrGet("src"))
            elif skill and token.type == "text" and re.search(r"\[[A-Za-z][\w -]*\]", token.content):
                raise ValueError(f"unresolved citation in {block.content}")
    if skill and not env.get("references"):
        raise ValueError("expected reference links to primary sources")
    if env.get("duplicate_refs"):
        raise ValueError("duplicate Markdown reference")
    targets.update(ref["href"] for ref in env.get("references", {}).values())
    return targets


def check_link(path, target):
    url = urlsplit(target)
    if url.scheme == "https" and url.hostname:
        return urldefrag(target).url
    if url.scheme or url.netloc or not target or url.path.startswith("/"):
        raise ValueError(f"expected HTTPS or a relative path: {target!r}")
    dest = (path.parent / unquote(url.path)).resolve() if url.path else path
    if not dest.is_relative_to(ROOT) or not dest.exists():
        raise ValueError(f"missing or out-of-tree target: {target}")
    if url.fragment:
        headings = re.findall(r"^#+ (.+)$", dest.read_text(encoding="utf-8"), re.M)
        anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
        if unquote(url.fragment) not in anchors:
            raise ValueError(f"missing heading: {target}")


def fetch(url):
    request = Request(url, headers={"User-Agent": "hardware-agent-skills link check"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=25) as response:
                prefix = response.read(1024)
                if not prefix or not response.url.startswith("https://"):
                    raise ValueError("empty response or insecure redirect")
                if urlsplit(url).path.endswith(".pdf") and b"%PDF-" not in prefix:
                    raise ValueError("expected a PDF")
                return
        except (OSError, ValueError) as exc:
            if attempt == 2:
                return f"{url}: {exc}"
            time.sleep(2 ** attempt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="also request HTTPS links")
    args = parser.parse_args()
    errors = []
    external = set()
    cases = local = 0
    files = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "*.md"],
        cwd=ROOT, text=True,
    )
    docs = {ROOT / name for name in files.split("\0") if name}
    skills = {p / "SKILL.md" for p in (ROOT / "skills").iterdir() if p.is_dir()}
    if not skills:
        errors.append("No skills found")
    readme = ROOT / "README.md"
    for path in sorted(docs | skills | {readme}):
        try:
            text = path.read_text(encoding="utf-8")
            if path in skills:
                text = skill_body(path, text)
                cases += check_evals(path.parent.name)
            targets = links(text, skill=path in skills)
            if (path in skills or path == readme) and SHEETSDATA not in targets:
                raise ValueError("missing SheetsData link")
            for target in targets:
                url = check_link(path, target)
                if url:
                    external.add(url)
                else:
                    local += 1
        except (OSError, ValueError, yaml.YAMLError) as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
    if args.online:
        with ThreadPoolExecutor(max_workers=5) as pool:
            errors.extend(filter(None, pool.map(fetch, sorted(external))))
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"{len(skills)} skills, {cases} paired cases, {local} local links,"
          f" {len(external)} HTTPS URLs ({'fetched' if args.online else 'syntax only'})")


if __name__ == "__main__":
    main()
