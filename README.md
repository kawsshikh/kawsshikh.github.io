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

For sections with subsections in the left panel, give each section its own subfolder. Its `index.md` is the section's first page, and the other files are its subsections:

```text
content/
  hardware/
    index.md
    03-tpu/
      index.md
      01-systolic-arrays.md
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
| `full_name` | Spelled-out name, such as Retrieval-Augmented Generation. Helps people find the page in search | None |
| `description` | Text in the landing page box (up to about 100 characters) | The first paragraph |
| `stage` | Which step of the home page learning path the topic belongs to, such as `agents`. The steps are listed under `[[stages]]` in `site.toml` | "More notes" at the end |
| `topic_order` | Position among the topics in the same step, as a number | Alphabetical |
| `title` | Chapter title | The `#` heading |
| `order` | Position among the files in the same folder, as a number. In a subfolder's `index.md`, the position of the whole section | File name |
| `story` | A short summary of the topic's running example, shown folded at the top of every lesson after the first, for readers who arrive from search mid-story. Put `story: false` in a file to hide it on that file's lessons | None |
| `cover` | Picture for the topic's card on the home page, such as `images/banner.jpeg`. A small copy is made automatically | The topic's first picture |
| `split: false` | Keeps the whole file on one page | Each `##` becomes a page |

### Search engines

Each lesson gets its own title, description and sitemap entry automatically. To choose the text Google shows under a lesson, add a hidden line below its heading (about 150 characters):

```text
## 1.4 Chunk

<!-- description: RAG chunking strategies compared, with examples. -->
```

Without it, the first paragraph is used.

### Message bubble

The 💬 button on every page emails you the visitor's message through [Web3Forms](https://web3forms.com). The access key is `message_key` in `site.toml`. Without a key, the button opens the visitor's own email app instead.

The site name, About me text, contact details and links are in [`site.toml`](site.toml).

## The desktop app

**AI Notes Manager** adds, edits, previews and publishes notes without a terminal. Open it from its desktop icon, or with `python tools/manager.py`.

- **Add zip / folder / .md file** puts notes on the site as a topic and asks which home page step they belong to.
- **Preview** shows the site on your computer only.
- **Publish** lists every change, then sends them to GitHub after you confirm.

Replaced and removed notes are kept in `.backup/`, which stays on your computer. To make the desktop icon on another Windows laptop, install [Python](https://www.python.org) and [Git](https://git-scm.com), run `pip install -r requirements.txt`, then run this in PowerShell from the project folder:

```powershell
powershell -ExecutionPolicy Bypass -File tools\make-shortcut.ps1
```

## Preview on your computer

```text
pip install -r requirements.txt
python build.py --serve
```

Then open <http://localhost:8000>.

## First-time setup

In the repository on GitHub, go to **Settings → Pages** and set **Source** to **GitHub Actions**. After that, every push to `main` publishes the site.
