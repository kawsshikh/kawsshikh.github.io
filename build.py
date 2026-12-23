"""Turn the Markdown in content/ into the website in dist/.

    python build.py            build once
    python build.py --serve    build, then preview at http://localhost:8000

Each folder (or single .md file) directly inside content/ is a topic.
Each .md file in a topic folder is a chapter, and each "##" heading is a lesson.
A subfolder is a section of the sidebar: its index.md comes first, then its other files.
"""

import argparse
import functools
import html
import http.server
import json
import os
import posixpath
import re
import shutil
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from jinja2 import Environment, FileSystemLoader
from markdown_it import MarkdownIt
from markdown_it.token import Token
from markupsafe import Markup
from mdit_py_plugins.tasklists import tasklists_plugin
from PIL import Image
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

ROOT = Path(__file__).parent
STATIC = "_static"  # output folder for css/js; topics can't start with "_"
SHORT_INTRO_WORDS = 40  # text above the first "##" shorter than this joins lesson one
CALLOUTS = {"💡": "tip", "⚠": "warning", "🎁": "story"}
ALERTS = {"NOTE": "tip", "TIP": "tip", "IMPORTANT": "warning", "WARNING": "warning", "CAUTION": "warning"}
WARNINGS = []


def warn(source, message):
    """Report a problem without stopping the build (GitHub shows these on the run)."""
    WARNINGS.append(message)
    prefix = f"::warning file={source}::" if os.environ.get("GITHUB_ACTIONS") else f"warning: {source}: "
    print(prefix + message)


# ---------- Markdown ----------

def highlight_code(code, lang, _attrs):
    try:
        lexer = get_lexer_by_name(lang)
    except ClassNotFound:
        return ""  # markdown-it falls back to plain escaped text
    return f'<pre class="highlight"><code>{highlight(code, lexer, HtmlFormatter(nowrap=True))}</code></pre>'


MD = MarkdownIt("gfm-like", {"highlight": highlight_code, "html": True}).use(
    tasklists_plugin, enabled=True, label=True
)
MD.add_render_rule("table_open", lambda *_: '<div class="table-wrap" tabindex="0"><table>\n')
MD.add_render_rule("table_close", lambda *_: "</table></div>\n")


def plain_text(inline):
    """The visible text of an inline token, without Markdown syntax."""
    parts = []
    for token in inline.children or []:
        if token.type in ("text", "code_inline"):
            parts.append(token.content)
        elif token.type in ("softbreak", "hardbreak"):
            parts.append(" ")
    return "".join(parts).strip()


def text_of(tokens):
    return " ".join(
        plain_text(t) if t.type == "inline" else t.content.strip()
        for t in tokens
        if t.type in ("inline", "fence", "code_block")
    )


def github_slug(text):
    """The anchor GitHub gives a heading, so links written for GitHub still work."""
    return re.sub(r"[^\w\- ]", "", text.lower()).strip().replace(" ", "-")


def url_slug(text, fallback):
    text = re.sub(r"^\s*\d+(\.\d+)*[.):]?\s+", "", text)  # "1.4 Chunk" -> "Chunk"
    text = re.sub(r"['’]", "", text.lower())
    return re.sub(r"[\W_]+", "-", text).strip("-") or fallback


def unique(slug, used):
    candidate, n = slug, 2
    while candidate in used:
        candidate, n = f"{slug}-{n}", n + 1
    used.add(candidate)
    return candidate


def read_front_matter(text, source):
    """Split optional `key: value` lines between --- markers from the Markdown."""
    match = re.match(r"---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", text, re.S | re.M)
    if not match:
        return {}, text
    meta = {}
    for line in match[1].splitlines():
        key, colon, value = line.partition(":")
        if colon and not line.startswith((" ", "\t", "#")):
            meta[key.strip().lower()] = value.strip().strip("\"'")
    if not meta and match[1].strip():
        return {}, text  # a horizontal rule, not front matter
    if "order" in meta:
        try:
            meta["order"] = float(meta["order"])
        except ValueError:
            warn(source, f'"order" should be a number, not "{meta.pop("order")}"')
    return meta, text[match.end():]


# ---------- Site structure ----------

@dataclass
class Lesson:
    title: str
    tokens: list
    source: Path
    url: str = ""  # without .html: GitHub Pages serves rag/fuse.html at rag/fuse
    toc: list = field(default_factory=list)
    html: str = ""
    description: str = ""
    image: str = ""

    @property
    def file(self):
        return f"{self.url}index.html" if self.url.endswith("/") else f"{self.url}.html"


@dataclass
class Chapter:
    title: str
    source: Path
    meta: dict
    lessons: list
    anchors: dict = field(default_factory=dict)  # GitHub anchor -> (lesson, id)
    folder: str = ""  # subfolder of the topic that holds the file, if any


@dataclass
class Section:
    """A heading in the sidebar with the lessons under it."""
    title: str
    lessons: list


@dataclass
class Topic:
    slug: str
    title: str
    description: str
    order: float
    chapters: list
    full_name: str = ""
    story: str = ""
    stage: str = ""  # step of the learning path on the home page, from front matter "stage:"
    cover: str = ""  # picture for the home page card, from front matter "cover:" or the first image

    @property
    def lessons(self):
        return [lesson for chapter in self.chapters for lesson in chapter.lessons]

    @property
    def sections(self):
        """Sidebar groups: one per subfolder, and one per file that isn't in a subfolder."""
        sections, folder = [], None
        for chapter in self.chapters:
            if chapter.folder and chapter.folder == folder:
                sections[-1].lessons.extend(chapter.lessons)
            else:
                named = not chapter.folder or is_index(chapter.source)
                title = chapter.title if named else title_from_name(chapter.folder)
                sections.append(Section(title, list(chapter.lessons)))
            folder = chapter.folder
        return sections


def is_index(path):
    return path.stem.lower() in ("readme", "index")


def natural_key(path):
    if is_index(path):
        return (0, [])
    return (1, [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in re.split(r"(\d+)", path.name.lower()) if p])


def title_from_name(name):
    words = re.sub(r"^\d+[-_. ]+", "", name).replace("-", " ").replace("_", " ").split()
    return " ".join(w.upper() if len(w) <= 3 and w.islower() else w[:1].upper() + w[1:] for w in words) or name


def load_chapter(path):
    text = path.read_text(encoding="utf-8-sig")
    meta, text = read_front_matter(text, path)
    tokens = MD.parse(text)

    # The first heading is the title, if it's an H1.
    title = meta.get("title")
    first = next((i for i, t in enumerate(tokens) if t.type == "heading_open"), None)
    if first is not None and tokens[first].tag == "h1":
        title = title or plain_text(tokens[first + 1])
        del tokens[first:first + 3]
    title = title or title_from_name(path.stem)

    starts = []
    if meta.get("split", "true").lower() not in ("false", "no", "off"):
        starts = [i for i, t in enumerate(tokens)
                  if t.type == "heading_open" and t.level == 0 and t.tag in ("h1", "h2")]
    if not starts:
        return Chapter(title, path, meta, [Lesson(title, tokens, path)])

    lessons = []
    for start, end in zip(starts, starts[1:] + [len(tokens)]):
        lesson_title = plain_text(tokens[start + 1]) or title
        lessons.append(Lesson(lesson_title, tokens[start + 3:end], path))
    intro = tokens[:starts[0]]
    if len(text_of(intro).split()) >= SHORT_INTRO_WORDS:
        lessons.insert(0, Lesson(title, intro, path))
    else:
        lessons[0].tokens = intro + lessons[0].tokens
    return Chapter(title, path, meta, lessons)


def take_description(lesson):
    """Remove and return a hidden `<!-- description: ... -->` line, if the lesson has one."""
    for i, token in enumerate(lesson.tokens):
        if token.type == "html_block":
            match = re.fullmatch(r"\s*<!--\s*description:\s*(.*?)\s*-->\s*", token.content, re.S | re.I)
            if match:
                del lesson.tokens[i]
                return " ".join(match[1].split())
    return ""


def first_paragraph(topic_lessons, limit=200):
    for lesson in topic_lessons:
        for i, token in enumerate(lesson.tokens):
            if token.type == "paragraph_open" and token.level == 0:
                text = plain_text(lesson.tokens[i + 1])
                if len(text) > 30:
                    if len(text) > limit:
                        text = text[:limit].rsplit(" ", 1)[0].rstrip(",;:")
                        text += "" if text.endswith((".", "!", "?")) else "…"
                    return text
    return ""


def load_topic(path):
    if path.is_dir():
        files = [p for p in path.rglob("*.md")
                 if not any(part.startswith(("_", ".")) for part in p.relative_to(path).parts)]
    else:
        files = [path]
    chapters = [load_chapter(p) for p in files if p.read_text(encoding="utf-8-sig").strip()]
    if not chapters:
        return None

    # "order" ranks a file among its neighbors; in an index.md it ranks the whole folder.
    orders = {c.source.parent if is_index(c.source) else c.source: c.meta.get("order", float("inf"))
              for c in chapters}

    def position(chapter):
        steps = [p for p in reversed([chapter.source, *chapter.source.parents]) if path in p.parents]
        return [(-1 if is_index(p) else orders.get(p, float("inf")), natural_key(p)) for p in steps]

    if path.is_dir():
        for chapter in chapters:
            parts = chapter.source.relative_to(path).parts
            chapter.folder = parts[0] if len(parts) > 1 else ""
        chapters.sort(key=position)

    def from_meta(key):
        return next((c.meta[key] for c in chapters if c.meta.get(key)), "")

    name = path.name if path.is_dir() else path.stem
    title = from_meta("topic") or (title_from_name(name) if path.is_dir() else chapters[0].title)
    topic = Topic(
        slug=url_slug(re.sub(r"^\d+[-_. ]+", "", name), "topic"),
        title=title,
        description="",
        order=next((c.meta["topic_order"] for c in chapters if "topic_order" in c.meta), ""),
        chapters=chapters,
    )
    topic.full_name = from_meta("full_name")
    topic.stage = from_meta("stage")
    cover = next((c for c in chapters if c.meta.get("cover")), None)
    if cover:
        topic.cover = posixpath.normpath(posixpath.join(cover.source.parent.relative_to(path.parent).as_posix(), cover.meta["cover"]))
    topic.story = next((c.meta["story"] for c in chapters if c.meta.get("story", "").lower() not in ("", "false", "no", "off")), "")
    topic.description = from_meta("description") or first_paragraph(topic.lessons)

    # A lesson can't share its name with an image folder: rag/images would open the folder.
    used = {"index"} | ({p.name.lower() for p in path.iterdir() if p.is_dir()} if path.is_dir() else set())
    for i, lesson in enumerate(topic.lessons):
        page = "" if i == 0 else unique(url_slug(lesson.title, f"lesson-{i + 1}"), used)
        lesson.url = f"{topic.slug}/{page}"
        lesson.description = (take_description(lesson) or first_paragraph([lesson], 155)
                              or f"{lesson.title}: {topic.description}")
    return topic


def load_topics(content):
    topics = []
    for path in sorted(content.iterdir(), key=natural_key):
        if path.name.startswith(("_", ".")) or path.name.lower() == "readme.md":
            continue
        if path.is_dir() or path.suffix.lower() == ".md":
            topic = load_topic(path)
            if topic:
                topics.append(topic)
    used = {}
    for topic in topics:
        if topic.slug in used:
            raise SystemExit(f'Two topics are both named "{topic.slug}". Rename one of them in content/.')
        used[topic.slug] = topic

    def order(topic):
        try:
            return float(topic.order)
        except ValueError:
            return float("inf")

    return sorted(topics, key=order)


# ---------- Rendering ----------

def prepare_headings(topic):
    """Give headings ids, shift them so each lesson has one H1, and record anchors."""
    for chapter in topic.chapters:
        seen = {}

        def anchor_for(text):
            base = github_slug(text)
            n = seen[base] = seen.get(base, -1) + 1
            return f"{base}-{n}" if n else base

        chapter.anchors[anchor_for(chapter.title)] = (chapter.lessons[0], "")
        for lesson in chapter.lessons:
            if lesson.title != chapter.title:
                chapter.anchors[anchor_for(lesson.title)] = (lesson, "")
            headings = [(i, t) for i, t in enumerate(lesson.tokens) if t.type == "heading_open"]
            shift = 2 - min((int(t.tag[1]) for _, t in headings), default=2)
            for i, token in headings:
                text = plain_text(lesson.tokens[i + 1])
                anchor = anchor_for(text)
                level = min(6, int(token.tag[1]) + shift)
                token.tag = lesson.tokens[i + 2].tag = f"h{level}"
                token.attrSet("id", anchor)
                chapter.anchors[anchor] = (lesson, anchor)
                if level == 2:
                    lesson.toc.append((anchor, text))


def mark_callouts(tokens):
    """Style blockquotes that open with 💡 / ⚠️ / 🎁 or a GitHub [!NOTE] marker."""
    for i, token in enumerate(tokens):
        if token.type != "blockquote_open" or i + 2 >= len(tokens) or tokens[i + 2].type != "inline":
            continue
        children = tokens[i + 2].children or []
        if not children or children[0].type != "text":
            continue
        first = children[0]
        alert = re.match(r"\[!(\w+)\]\s*", tokens[i + 2].content)
        if alert and alert[1].upper() in ALERTS:
            token.attrSet("class", f"callout {ALERTS[alert[1].upper()]}")
            # The marker may be split over several text tokens; drop them up to the line break.
            end = next((n for n, c in enumerate(children) if c.type == "softbreak"), None)
            label = Token("html_inline", "", 0, content=f"<strong>{alert[1].capitalize()}</strong><br>")
            tokens[i + 2].children = [label] + (children[end + 1:] if end is not None else [])
            continue
        for emoji, kind in CALLOUTS.items():
            if first.content.startswith(emoji):
                token.attrSet("class", f"callout {kind}")


class Site:
    def __init__(self, content, out):
        self.content, self.out = content, out
        self.config = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
        self.topics = load_topics(content)
        self.stages = self.make_stages()
        self.chapters = {c.source.resolve(): c for t in self.topics for c in t.chapters}
        self.env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True,
                               trim_blocks=True, lstrip_blocks=True)

    def make_stages(self):
        """Group topics into the learning-path steps listed in site.toml, in that order."""
        stages = [dict(stage, number=i + 1, topics=[]) for i, stage in enumerate(self.config.get("stages", []))]
        by_name = {name.lower(): stage for stage in stages for name in (stage.get("id", ""), stage["title"]) if name}
        others = {"id": "more", "title": "More notes", "about": "", "planned": [], "number": None, "topics": []}
        for topic in self.topics:
            stage = by_name.get(topic.stage.lower())
            if topic.stage and not stage:
                warn(topic.chapters[0].source, f'stage "{topic.stage}" is not one of the stages in site.toml')
            (stage or others)["topics"].append(topic)
        for stage in stages:  # a planned topic disappears once its notes are written
            written = {name.lower() for t in stage["topics"] for name in (t.title, t.full_name) if name}
            stage["planned"] = [name for name in stage.get("planned", []) if name.lower() not in written]
        if others["topics"]:
            stages.append(others)
        # Topic bar, search and "Start reading" follow the path order too
        self.topics = [t for stage in stages for t in stage["topics"]]
        return stages

    def resolve(self, link, lesson):
        """Rewrite a link or image path from the Markdown so it works on the site."""
        parts = urlsplit(link)
        if parts.scheme or parts.netloc or link.startswith("/"):
            return link
        target = (lesson.source.parent / unquote(parts.path)).resolve() if parts.path else lesson.source.resolve()
        here = posixpath.dirname(lesson.url)

        chapter = self.chapters.get(target)
        if chapter:
            page, anchor = chapter.lessons[0], ""
            if parts.fragment:
                found = chapter.anchors.get(unquote(parts.fragment).lower())
                if found:
                    page, anchor = found
                else:
                    warn(lesson.source, f"no heading matches the link {link}")
            url = quote(posixpath.relpath(page.url, here)) + ("/" if page.url.endswith("/") else "")
            return f"{url}#{quote(anchor)}" if anchor else url

        if not target.exists():
            warn(lesson.source, f"file not found: {link}")
            return link
        if not target.is_relative_to(self.content.resolve()):
            warn(lesson.source, f"{link} is outside content/, so it won't be on the site")
            return link
        url = quote(posixpath.relpath(target.relative_to(self.content.resolve()).as_posix(), here))
        return url + (f"#{parts.fragment}" if parts.fragment else "")

    def render_lesson(self, lesson):
        mark_callouts(lesson.tokens)
        images = 0
        for token in lesson.tokens:
            for child in token.children or []:
                if child.type == "link_open":
                    child.attrSet("href", self.resolve(child.attrGet("href") or "", lesson))
                elif child.type == "image":
                    child.attrSet("src", self.resolve(child.attrGet("src") or "", lesson))
                    self.size_image(child, lesson)
                    if images:
                        child.attrSet("loading", "lazy")
                    images += 1
                elif child.type == "html_inline":
                    child.content = self.fix_html(child.content, lesson)
            if token.type == "html_block":
                token.content = self.fix_html(token.content, lesson)
        lesson.html = Markup(MD.renderer.render(lesson.tokens, MD.options, {}))

    def size_image(self, image, lesson):
        """Add width and height so the page doesn't jump while images load."""
        src = image.attrGet("src")
        if urlsplit(src).scheme or src.startswith("/"):
            return
        url = posixpath.normpath(posixpath.join(posixpath.dirname(lesson.url), src))
        path = self.content / unquote(url)
        try:
            with Image.open(path) as picture:
                width, height = picture.size
        except OSError:  # missing, or a format without pixels such as SVG
            return
        image.attrSet("width", str(width))
        image.attrSet("height", str(height))
        lesson.image = lesson.image or url

    def structured_data(self, topic=None, lesson=None):
        """Describe the page to search engines (schema.org JSON-LD)."""
        base = self.config["url"]
        author = {"@type": "Person", "name": self.config["author"], "url": base,
                  "sameAs": [self.config[k] for k in ("linkedin", "github") if self.config.get(k)]}
        website = {"@type": "WebSite", "name": self.config["title"], "url": base}
        if lesson is None:
            graph = [website | {"description": self.config["tagline"], "author": author, "inLanguage": "en"}]
        else:
            url = base + quote(lesson.url)
            article = {"@type": "TechArticle", "headline": lesson.title, "description": lesson.description,
                       "url": url, "mainEntityOfPage": url, "inLanguage": "en", "author": author,
                       "isPartOf": website, "about": topic.full_name or topic.title}
            if lesson.image:
                article["image"] = base + lesson.image
            trail = [(self.config["title"], base), (topic.title, base + quote(topic.lessons[0].url))]
            if lesson is not topic.lessons[0]:
                trail.append((lesson.title, url))
            graph = [article, {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i, "name": name, "item": item}
                for i, (name, item) in enumerate(trail, 1)]}]
        data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
        return Markup(data.replace("<", "\\u003c"))

    def make_covers(self):
        """Shrink each topic's picture into a small card image so the home page loads fast."""
        folder = self.out / STATIC / "covers"
        folder.mkdir(parents=True, exist_ok=True)
        for topic in self.topics:
            source = topic.cover or next((lesson.image for lesson in topic.lessons if lesson.image), "")
            topic.cover = ""
            if not source:
                continue
            try:
                with Image.open(self.content / unquote(source)) as picture:
                    picture = picture.convert("RGB")
                    picture.thumbnail((480, 480))
                    picture.save(folder / f"{topic.slug}.webp", quality=80)
            except OSError:
                warn(topic.chapters[0].source, f"cover picture {source} can't be opened")
                continue
            topic.cover = f"{STATIC}/covers/{topic.slug}.webp"

    def write_sitemap(self):
        base = self.config["url"]
        pages = [""] + [quote(lesson.url) for topic in self.topics for lesson in topic.lessons]
        urls = "".join(f"  <url><loc>{html.escape(base + page)}</loc></url>\n" for page in pages)
        (self.out / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
        (self.out / "robots.txt").write_text(
            f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n", encoding="utf-8")

    def fix_html(self, content, lesson):
        """Resolve src/href inside raw HTML such as <img src="images/x.png" width="400">."""
        def replace(match):
            return match[1] + html.escape(self.resolve(html.unescape(match[2]), lesson)) + '"'
        return re.sub(r'(<(?:img|a|source|video)\b[^>]*?\s(?:src|href)=")([^"]*)"', replace, content)

    def write(self, file, template, url="", **context):
        path = self.out / file
        path.parent.mkdir(parents=True, exist_ok=True)
        root = "../" * file.count("/")
        page = self.env.get_template(template).render(
            site=self.config, topics=self.topics, root=root, canonical=self.config["url"] + quote(url),
            static=f"{root}{STATIC}/", **context)
        path.write_text(page, encoding="utf-8", newline="\n")

    def copy_files(self):
        """Copy images and other attachments next to the pages that use them."""
        for path in self.content.rglob("*"):
            relative = path.relative_to(self.content)
            if (path.is_file() and path.suffix.lower() != ".md"
                    and not any(part.startswith(("_", ".")) for part in relative.parts)):
                target = self.out / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)

        static = self.out / STATIC
        shutil.copytree(ROOT / "static", static)
        light = HtmlFormatter(style="default").get_style_defs(".highlight")
        dark = HtmlFormatter(style="github-dark").get_style_defs('[data-theme="dark"] .highlight')
        (static / "code.css").write_text(f"{light}\n{dark}\n", encoding="utf-8")

    def write_search_index(self):
        index = [
            {"t": lesson.title, "c": topic.title, "u": lesson.url, "x": text_of(lesson.tokens)}
            for topic in self.topics for lesson in topic.lessons
        ]
        (self.out / STATIC / "search-index.js").write_text(
            f"window.SEARCH_INDEX = {json.dumps(index, ensure_ascii=False)};", encoding="utf-8")

    def build(self):
        if self.out.exists():
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True)
        self.copy_files()
        for topic in self.topics:
            prepare_headings(topic)
        self.write_search_index()
        for topic in self.topics:
            lessons = topic.lessons
            for i, lesson in enumerate(lessons):
                self.render_lesson(lesson)
                chapter = next(c for c in topic.chapters if lesson in c.lessons)
                show_story = i > 0 and chapter.meta.get("story", "").lower() not in ("false", "no", "off")
                self.write(lesson.file, "lesson.html", url=lesson.url, topic=topic, lesson=lesson,
                           story=topic.story if show_story else "",
                           structured_data=self.structured_data(topic, lesson),
                           previous=lessons[i - 1] if i else None,
                           next=lessons[i + 1] if i + 1 < len(lessons) else None)
        self.make_covers()
        self.write("index.html", "home.html", structured_data=self.structured_data(),
                   lesson_count=sum(len(t.lessons) for t in self.topics), stages=self.stages)
        self.write_sitemap()
        self.write("404.html", "404.html")
        print(f"Built {len(self.topics)} topic(s), {sum(len(t.lessons) for t in self.topics)} lessons, "
              f"{len(WARNINGS)} warning(s) -> {self.out}")


class PreviewHandler(http.server.SimpleHTTPRequestHandler):
    """Serve pages without .html in the address, as GitHub Pages does."""

    def translate_path(self, path):
        local = super().translate_path(path)
        return f"{local}.html" if not os.path.exists(local) and os.path.isfile(f"{local}.html") else local


def main():
    parser = argparse.ArgumentParser(description="Build the site from content/.")
    parser.add_argument("--serve", action="store_true", help="preview the site at http://localhost:8000")
    parser.add_argument("--content", type=Path, default=ROOT / "content")
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    Site(args.content, args.out).build()
    if args.serve:
        handler = functools.partial(PreviewHandler, directory=args.out)
        print("Preview: http://localhost:8000 (Ctrl+C to stop)")
        try:
            http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
