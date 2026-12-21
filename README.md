# AI Notes

A W3Schools-style site for my AI guides. Every page is generated from the Markdown in [`content/`](content/). There is no HTML to edit.

**Read it at [kawsshikh.github.io](https://kawsshikh.github.io/)**

## Add a topic

1. Put a Markdown file in `content/`, for example `content/ai-agents.md`. On GitHub: open `content/`, then **Add file → Upload files**.
2. Commit to `main`.

GitHub Actions rebuilds the site, and the topic appears in the top bar, on the home page and in search.

| In your Markdown | On the site |
| --- | --- |
| `# Title` | The topic (or chapter) title |
| Each `## Heading` | A lesson with its own page, in the sidebar |
| `###` and below | Headings inside the lesson |
| `> 💡`, `> ⚠️`, `> 🎁` or `> [!NOTE]` | Colored callout boxes |
| `- [ ] item` | A checklist that remembers what's ticked |

### Bigger topics

Use a folder, with one file per chapter. Number the files to set their order, and keep images inside the folder:

```text
content/
  rag/
    01-introduction.md
    02-phase-1-ingestion-and-indexing.md
    images/
```

Links between `.md` files and to images work the same on GitHub and on the site. Files and folders starting with `_` are ignored, which is handy for drafts.

### Optional settings

Put any of these at the very top of a Markdown file, between `---` lines:

```text
---
topic: RAG
description: How Retrieval-Augmented Generation works.
---
```

| Setting | What it sets | Default |
| --- | --- | --- |
| `topic` | Topic name | The folder name, or the title of a single file |
| `description` | Text in the home page box (about 3 lines show) | The first paragraph |
| `topic_order` | Position among topics, as a number | Alphabetical |
| `title` | Chapter title | The `#` heading |
| `order` | Position among chapters, as a number | File name |
| `split: false` | Keeps the whole file on one page | Each `##` becomes a page |

The site name, front-page introduction and links are in [`site.toml`](site.toml).

## Preview on your computer

```text
pip install -r requirements.txt
python build.py --serve
```

Then open <http://localhost:8000>.

## First-time setup

In the repository on GitHub, go to **Settings → Pages** and set **Source** to **GitHub Actions**. After that, every push to `main` publishes the site.
