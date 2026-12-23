"""AI Notes Manager: add, edit, preview and publish the website without a terminal.

Run it with `python tools/manager.py`, or from the desktop icon described in README.md.
The app uses the build.py in the project folder, so changes there apply straight away.
"""

import contextlib
import functools
import http.server
import importlib.util
import io
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
import traceback
import webbrowser
import zipfile
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

APP = "AI Notes Manager"
PICTURES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}


class Problem(Exception):
    """An error with a message meant for the person using the app."""


# ---------- Files, building and publishing (no windows in here) ----------

class Project:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.content = self.root / "content"
        self.out = self.root / "dist"
        self.server = None

    @staticmethod
    def is_project(folder):
        folder = Path(folder)
        return (folder / "build.py").is_file() and (folder / "content").is_dir()

    # Building

    def builder(self):
        spec = importlib.util.spec_from_file_location("site_build", self.root / "build.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules["site_build"] = module
        spec.loader.exec_module(module)
        return module

    def build(self):
        """Build the site. Returns (site, list of warnings)."""
        module, output = self.builder(), io.StringIO()
        try:
            with contextlib.redirect_stdout(output):
                site = module.Site(self.content, self.out)
                site.build()
        except SystemExit as error:
            raise Problem(str(error)) from error
        warnings = [line.removeprefix("warning: ").replace(str(self.content) + os.sep, "")
                    for line in output.getvalue().splitlines() if line.startswith("warning: ")]
        return site, warnings

    def preview(self, file=None):
        """Build, serve the site on this computer, and return (address, warnings)."""
        site, warnings = self.build()
        if not self.server:
            handler = functools.partial(self.builder().PreviewHandler, directory=self.out)
            self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            threading.Thread(target=self.server.serve_forever, daemon=True).start()
        page = ""
        if file:
            page = next((lesson.url for topic in site.topics for lesson in topic.lessons
                         if lesson.source.resolve() == Path(file).resolve()), "")
        return f"http://localhost:{self.server.server_address[1]}/{page}", warnings

    # Topics

    def topic_path(self, path):
        """The topic (folder or file directly inside content/) that holds a path."""
        return self.content / Path(path).relative_to(self.content).parts[0]

    def topic(self, path):
        with contextlib.redirect_stdout(io.StringIO()):
            return self.builder().load_topic(path)

    def stages(self):
        import tomllib
        config = tomllib.loads((self.root / "site.toml").read_text(encoding="utf-8"))
        return [(stage["id"], stage["title"]) for stage in config.get("stages", [])]

    def set_topic(self, path, **values):
        """Write settings such as stage into the front matter of the topic's first file."""
        file = self.topic(path).chapters[0].source
        text, newline = read_text(file)
        match = re.match(r"---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", text, re.S | re.M)
        lines, rest = (match[1].splitlines(), text[match.end():]) if match else ([], "\n" + text)
        for key, value in values.items():
            lines = [line for line in lines if not re.match(rf"{key}\s*:", line, re.I)]
            lines.append(f"{key}: {value}")
        write_text(file, "---\n" + "\n".join(lines) + "\n---\n" + rest, newline)

    def back_up(self, path):
        """Move a file or folder into .backup/ instead of deleting it."""
        folder = self.root / ".backup" / datetime.now().strftime("%Y-%m-%d %H-%M-%S-%f")
        folder.mkdir(parents=True)
        shutil.move(path, folder / Path(path).name)

    def import_target(self, source):
        """Where a .zip, folder or .md file would go. Always directly inside content/."""
        source = Path(source)
        if source.suffix.lower() == ".zip":
            with zipfile.ZipFile(source) as archive:
                names = [n for n in archive.namelist() if useful(n)]
            if not any(n.lower().endswith(".md") for n in names):
                raise Problem("There are no Markdown (.md) files in that zip.")
            tops = {n.split("/")[0] for n in names}
            single = len(tops) == 1 and all("/" in n for n in names)
            return self.content / (tops.pop() if single else source.stem)
        if source.is_dir() and not any(source.rglob("*.md")):
            raise Problem("There are no Markdown (.md) files in that folder.")
        return self.content / source.name

    def import_notes(self, source):
        """Copy notes into content/, backing up any topic they replace. Returns the new path."""
        source, target = Path(source).resolve(), self.import_target(source)
        if source.is_relative_to(self.content):
            raise Problem("Those notes are already in the website.")
        with tempfile.TemporaryDirectory() as temp:
            if source.suffix.lower() == ".zip":
                with zipfile.ZipFile(source) as archive:
                    archive.extractall(temp, [n for n in archive.namelist() if useful(n)])
                nested = Path(temp) / target.name
                source = nested if nested.is_dir() and len(list(Path(temp).iterdir())) == 1 else Path(temp)
            if target.exists():
                self.back_up(target)
            if source.is_dir():
                shutil.copytree(source, target, ignore=shutil.ignore_patterns(".git", "__MACOSX", ".DS_Store"))
            else:
                shutil.copy2(source, target)
        return target

    def add_picture(self, picture, note):
        """Copy a picture next to the note's topic and return the Markdown that shows it."""
        picture, note, topic = Path(picture), Path(note), self.topic_path(note)
        folder = (topic if topic.is_dir() else self.content) / "images"
        folder.mkdir(exist_ok=True)
        stem = re.sub(r"[^\w-]+", "-", picture.stem).strip("-").lower() or "picture"
        target, n = folder / f"{stem}{picture.suffix.lower()}", 2
        while target.exists() and target.read_bytes() != picture.read_bytes():
            target, n = folder / f"{stem}-{n}{picture.suffix.lower()}", n + 1
        if not target.exists():
            shutil.copy2(picture, target)
        return f"![{stem.replace('-', ' ')}]({Path(os.path.relpath(target, note.parent)).as_posix()})"

    # Git

    def git(self, *args):
        try:
            result = subprocess.run(
                ["git", "-c", "core.quotepath=false", *args], cwd=self.root, capture_output=True,
                text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL,
                env=os.environ | {"GIT_TERMINAL_PROMPT": "0", "GIT_EDITOR": "true"},
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except FileNotFoundError as error:
            raise Problem("Git isn't installed. Get it from https://git-scm.com") from error
        if result.returncode:
            raise Problem(f"git {args[0]} failed:\n\n{(result.stderr or result.stdout).strip()}")
        return result.stdout.rstrip()

    def pending(self):
        """What Publish would send: (changed files, number of commits not on GitHub yet)."""
        if self.git("branch", "--show-current") != "main":
            raise Problem('The project is not on the "main" branch, so it can\'t be published from here.')
        changes = self.git("status", "--porcelain", "--untracked-files=all").splitlines()
        return changes, int(self.git("rev-list", "--count", "@{upstream}..HEAD"))

    def publish(self, message):
        """Save every change to Git and send it to GitHub, which then updates the website."""
        changes, _ = self.pending()
        if changes:
            self.git("add", "-A")
            self.git("commit", "-m", message)
        self.git("fetch", self.git("config", "branch.main.remote"))
        if int(self.git("rev-list", "--count", "HEAD..@{upstream}")):
            try:
                self.git("rebase", "@{upstream}")
            except Problem as error:
                with contextlib.suppress(Problem):
                    self.git("rebase", "--abort")
                raise Problem("The same lines were changed on GitHub and on this computer, so nothing was "
                              "published. Your changes are safe here, saved as a Git commit.\n\n"
                              f"{error}") from error
        remote = self.git("config", "branch.main.remote")
        self.git("push", remote, "HEAD:" + self.git("config", "branch.main.merge"))


def useful(name):
    return not name.startswith("__MACOSX/") and not name.endswith(".DS_Store")


def read_text(path):
    """Text with plain newlines, plus the newline style to keep when saving."""
    raw = Path(path).read_bytes().decode("utf-8-sig")
    return raw.replace("\r\n", "\n"), "\r\n" if "\r\n" in raw else "\n"


def write_text(path, text, newline="\n"):
    Path(path).write_bytes(text.replace("\n", newline).encode("utf-8"))


# ---------- Window ----------

class App(tk.Tk):
    def __init__(self, project):
        super().__init__()
        self.project = project
        self.file, self.saved, self.newline, self.stamp = None, "", "\n", None
        self.jobs = queue.Queue()
        self.title(APP)
        with contextlib.suppress(tk.TclError):
            self.iconbitmap(default=Path(__file__).with_name("manager.ico"))
        self.geometry("1180x760")
        self.minsize(820, 480)
        ttk.Style(self).configure("Treeview", rowheight=int(26 * self.winfo_fpixels("1i") / 96))

        bar = ttk.Frame(self, padding=8)
        bar.pack(fill="x")
        self.buttons = []
        for text, command, side in (
                ("Add zip", self.add_zip, "left"), ("Add folder", self.add_folder, "left"),
                ("Add .md file", self.add_file, "left"), ("New page", self.new_page, "left"),
                ("Add picture", self.add_picture, "left"), ("Remove", self.remove, "left"),
                ("Publish", self.publish, "right"), ("Preview", self.preview, "right"),
                ("Save", self.save, "right")):
            button = ttk.Button(bar, text=text, command=command)
            button.pack(side=side, padx=3)
            self.buttons.append(button)

        panes = ttk.PanedWindow(self, orient="horizontal")
        self.status = ttk.Label(self, padding=(10, 6), text="Pick a page on the left to edit it.")
        self.status.pack(side="bottom", fill="x")
        panes.pack(fill="both", expand=True, padx=8)
        left, right = ttk.Frame(panes), ttk.Frame(panes)
        panes.add(left, weight=1)
        panes.add(right, weight=3)
        self.tree = ttk.Treeview(left, show="tree", selectmode="browse")
        self.tree.column("#0", width=300)
        self.text = tk.Text(right, wrap="word", undo=True, font=("Consolas", 11), padx=14, pady=10,
                            relief="flat", state="disabled")
        for widget, parent in ((self.tree, left), (self.text, right)):
            scroll = ttk.Scrollbar(parent, command=widget.yview)
            widget.configure(yscrollcommand=scroll.set)
            scroll.pack(side="right", fill="y")
            widget.pack(side="left", fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.text.bind("<<Modified>>", self.on_modified)
        self.bind("<Control-s>", lambda _: self.save())
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh()
        self.after(100, self.poll)

    def report_callback_exception(self, kind, error, trace):
        self.show_error(error)

    def show_error(self, error):
        known = isinstance(error, (Problem, OSError, UnicodeError, zipfile.BadZipFile))
        detail = str(error) if known else "".join(traceback.format_exception(error))[-1500:]
        self.status["text"] = "Something went wrong."
        messagebox.showerror(APP, detail, parent=self)

    # Background work, so the window doesn't freeze

    def run(self, message, work, done):
        self.status["text"] = message
        for button in self.buttons:
            button.state(["disabled"])

        def worker():
            try:
                self.jobs.put((done, work()))
            except BaseException as error:  # shown to the user by poll()
                self.jobs.put((self.show_error, error))
        threading.Thread(target=worker, daemon=True).start()

    def poll(self):
        try:
            done, result = self.jobs.get_nowait()
        except queue.Empty:
            pass
        else:
            for button in self.buttons:
                button.state(["!disabled"])
            try:
                done(result)
            except Exception as error:
                self.show_error(error)
        self.after(100, self.poll)

    # File list

    def refresh(self, select=None):
        opened = {i for i in self.walk() if self.tree.item(i, "open")}
        self.tree.delete(*self.tree.get_children())
        self.tree.insert("", "end", self.project.root / "site.toml", text="Site settings (site.toml)")

        def add(folder, parent):
            for path in sorted(folder.iterdir(), key=lambda p: (p.name != "index.md", p.name.lower())):
                if path.name.startswith(".") or (path.is_file() and path.suffix.lower() not in PICTURES | {".md"}):
                    continue
                self.tree.insert(parent, "end", path, text=path.name, open=str(path) in opened)
                if path.is_dir():
                    add(path, path)
        add(self.project.content, "")
        if select and self.tree.exists(select):
            self.tree.see(select)
            self.tree.selection_set(select)

    def walk(self, parent=""):
        for item in self.tree.get_children(parent):
            yield item
            yield from self.walk(item)

    def selected(self):
        chosen = self.tree.selection()
        return Path(chosen[0]) if chosen else None

    def on_select(self, _event):
        path = self.selected()
        if not path or path == self.file or path.suffix.lower() not in (".md", ".toml") or not path.is_file():
            return
        if not self.keep_changes():
            self.tree.selection_set(self.file)
            return
        self.open_file(path)

    # Editor

    def content_of_editor(self):
        return self.text.get("1.0", "end-1c")

    def is_dirty(self):
        return self.file is not None and self.content_of_editor() != self.saved

    def open_file(self, path):
        text, newline = read_text(path)
        self.text["state"] = "normal"
        self.text.delete("1.0", "end")
        self.text.insert("1.0", text)
        self.text.edit_reset()
        self.text.edit_modified(False)
        self.file, self.saved, self.newline, self.stamp = path, text, newline, path.stat().st_mtime_ns
        self.title(f"{path.name} - {APP}")
        self.status["text"] = str(path.relative_to(self.project.root))

    def close_file(self):
        self.text.delete("1.0", "end")
        self.text["state"] = "disabled"
        self.file, self.saved = None, ""
        self.title(APP)

    def on_modified(self, _event):
        if self.text.edit_modified():
            self.text.edit_modified(False)
            if self.file:
                self.title(f"{'* ' if self.is_dirty() else ''}{self.file.name} - {APP}")

    def save(self):
        """Save the open page. Returns False if the user backed out."""
        if not self.is_dirty():
            return True
        changed = self.file.exists() and self.file.stat().st_mtime_ns != self.stamp
        if changed and not messagebox.askyesno(
                APP, f"{self.file.name} was also changed by another program.\n\nOverwrite it with your version?",
                parent=self):
            return False
        text = self.content_of_editor()
        write_text(self.file, text, self.newline)
        self.saved, self.stamp = text, self.file.stat().st_mtime_ns
        self.title(f"{self.file.name} - {APP}")
        self.status["text"] = f"Saved {self.file.name}"
        return True

    def keep_changes(self):
        """Ask about unsaved changes. Returns False to stay on this page."""
        if not self.is_dirty():
            return True
        answer = messagebox.askyesnocancel(APP, f"Save the changes to {self.file.name}?", parent=self)
        return False if answer is None else self.save() if answer else True

    def close(self):
        if self.keep_changes():
            self.destroy()

    # Buttons

    def add_zip(self):
        self.add_notes(filedialog.askopenfilename(parent=self, filetypes=[("Zip files", "*.zip")]))

    def add_folder(self):
        self.add_notes(filedialog.askdirectory(parent=self, title="Pick the folder with your notes"))

    def add_file(self):
        self.add_notes(filedialog.askopenfilename(parent=self, filetypes=[("Markdown", "*.md")]))

    def add_notes(self, source):
        if not source or not self.keep_changes():
            return
        target, stage = self.project.import_target(source), ""
        if target.exists():
            if not messagebox.askyesno(APP, f'"{target.name}" is already on the website.\n\nReplace all of it with '
                                       "the new notes? The old version is kept in the .backup folder.", parent=self):
                return
            old = self.project.topic(target)
            stage = old.stage if old else ""
        self.close_file()
        target = self.project.import_notes(source)
        self.finish_topic(target, stage)

    def finish_topic(self, target, stage=""):
        """Place a new topic on the learning path, then show it in the list."""
        topic = self.project.topic(target)
        if topic and not topic.stage:
            picked = StageDialog(self, topic.title, self.project.stages(), stage).result
            if picked:
                title, stage = picked
                values = {"stage": stage} if stage else {}
                if title and title != topic.title:
                    values["topic"] = title
                if values:
                    self.project.set_topic(target, **values)
        self.refresh(topic.chapters[0].source if topic else target)
        self.status["text"] = f"Added {target.name}. Use Preview to check it, then Publish."

    def new_page(self):
        if not self.keep_changes():
            return
        chosen = self.selected()
        folder = self.project.content
        if chosen and chosen.is_relative_to(folder):
            folder = chosen if chosen.is_dir() else chosen.parent
        where = "a new topic" if folder == self.project.content else f'in "{folder.name}"'
        title = simpledialog.askstring("New page", f"Title of the page ({where}):", parent=self)
        if not title or not title.strip():
            return
        name = re.sub(r"[\W_]+", "-", title.lower()).strip("-") or "page"
        path = folder / f"{name}.md"
        if path.exists():
            raise Problem(f"{path.name} already exists there.")
        write_text(path, f"# {title.strip()}\n\nWrite here.\n")
        if folder == self.project.content:
            self.finish_topic(path)
        else:
            self.refresh(path)

    def add_picture(self):
        if not self.file or self.file.suffix.lower() != ".md":
            raise Problem("Open the page that should show the picture first.")
        picture = filedialog.askopenfilename(
            parent=self, filetypes=[("Pictures", " ".join(f"*{p}" for p in sorted(PICTURES)))])
        if picture:
            self.text.insert("insert", self.project.add_picture(picture, self.file))
            self.refresh(self.file)
            self.status["text"] = "Picture added where your cursor was."

    def remove(self):
        path = self.selected()
        if not path or not path.is_relative_to(self.project.content):
            raise Problem("Pick a page, picture or folder on the left first.")
        what = "this folder and everything in it" if path.is_dir() else "this file"
        if not messagebox.askyesno(APP, f"Remove {what} from the website?\n\n{path.relative_to(self.project.content)}"
                                   "\n\nA copy is kept in the .backup folder.", icon="warning", parent=self):
            return
        if self.file and (self.file == path or self.file.is_relative_to(path)):
            self.close_file()
        self.project.back_up(path)
        self.refresh()
        self.status["text"] = f"Removed {path.name}"

    def preview(self):
        if self.save():
            file = self.file
            self.run("Building the preview...", lambda: self.project.preview(file), self.show_preview)

    def show_preview(self, result):
        address, warnings = result
        webbrowser.open(address)
        self.status["text"] = f"Preview opened in your browser: {address}"
        if warnings:
            messagebox.showwarning(APP, "The preview works, but check these:\n\n" + "\n".join(warnings[:12]), parent=self)

    def publish(self):
        if self.save():
            self.run("Checking the website...", lambda: (self.project.build()[1], *self.project.pending()),
                     self.confirm_publish)

    def confirm_publish(self, result):
        warnings, changes, unsent = result
        if not changes and not unsent:
            self.status["text"] = "Nothing to publish: there are no changes since last time."
            return
        self.status["text"] = "Ready to publish."
        message = PublishDialog(self, warnings, changes, unsent).result
        if message is None:
            self.status["text"] = "Not published."
            return
        self.run("Publishing to GitHub...", lambda: self.project.publish(message), self.published)

    def published(self, _result):
        self.status["text"] = "Sent to GitHub. The website updates by itself shortly."
        if self.file and self.file.exists():
            self.open_file(self.file)  # GitHub may have had newer edits
        self.refresh(self.file)
        messagebox.showinfo(APP, "Sent to GitHub. The website updates by itself shortly.", parent=self)


class StageDialog(simpledialog.Dialog):
    """Asks for a topic's name and its step on the home page."""

    def __init__(self, parent, name, stages, stage=""):
        self.name, self.stages, self.stage, self.result = name, stages, stage, None
        super().__init__(parent, "Where does this topic go?")

    def body(self, frame):
        ttk.Label(frame, text="Topic name").grid(sticky="w", pady=(4, 2))
        self.entry = ttk.Entry(frame, width=44)
        self.entry.insert(0, self.name)
        self.entry.grid(sticky="we")
        ttk.Label(frame, text="Step on the home page").grid(sticky="w", pady=(12, 2))
        self.box = ttk.Combobox(frame, state="readonly", width=42,
                                values=[title for _, title in self.stages] + ["More notes (no step)"])
        ids = [i for i, _ in self.stages]
        self.box.current(ids.index(self.stage) if self.stage in ids else len(ids))
        self.box.grid(sticky="we", pady=(0, 8))
        return self.box

    def apply(self):
        index = self.box.current()
        self.result = (self.entry.get().strip(), self.stages[index][0] if index < len(self.stages) else "")


class PublishDialog(simpledialog.Dialog):
    """Shows exactly what will be sent before anything leaves the computer."""

    def __init__(self, parent, warnings, changes, unsent):
        self.warnings, self.changes, self.unsent, self.result = warnings, changes, unsent, None
        super().__init__(parent, "Publish to GitHub")

    def body(self, frame):
        kinds = {"?": "new", "A": "new", "D": "removed", "R": "renamed"}
        lines = [f"{kinds.get(c[:2].strip()[:1], 'changed'):<9}{c[3:]}" for c in self.changes]
        if self.unsent:
            lines.append(f"plus {self.unsent} saved commit(s) not on GitHub yet")
        if self.warnings:
            lines = ["CHECK THESE FIRST", *self.warnings, "", "WILL BE PUBLISHED", *lines]
        ttk.Label(frame, text="These changes will be public on GitHub and on your website:").pack(anchor="w")
        area = ttk.Frame(frame)
        area.pack(fill="both", expand=True, pady=6)
        box = tk.Text(area, width=92, height=18, font=("Consolas", 10), wrap="none")
        scroll = ttk.Scrollbar(area, command=box.yview)
        box.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        box.pack(side="left", fill="both", expand=True)
        box.insert("1.0", "\n".join(lines))
        box["state"] = "disabled"
        ttk.Label(frame, text="Describe the change").pack(anchor="w")
        self.entry = ttk.Entry(frame)
        self.entry.insert(0, "Update notes")
        self.entry.pack(fill="x", pady=(2, 8))
        return self.entry

    def buttonbox(self):
        row = ttk.Frame(self, padding=8)
        row.pack(fill="x")
        ttk.Button(row, text="Publish now", command=self.ok).pack(side="right", padx=4)
        ttk.Button(row, text="Cancel", command=self.cancel).pack(side="right")
        self.bind("<Escape>", self.cancel)

    def apply(self):
        self.result = self.entry.get().strip() or "Update notes"


def find_project():
    here = Path(__file__).resolve().parent
    for folder in (here, *here.parents):
        if Project.is_project(folder):
            return folder
    window = tk.Tk()
    window.withdraw()
    folder = filedialog.askdirectory(title="Pick the website's project folder (the one with build.py in it)")
    if folder and not Project.is_project(folder):
        messagebox.showerror(APP, "That folder doesn't have build.py and content/ in it.")
        folder = ""
    window.destroy()
    return folder


def main():
    # Opened from the desktop icon there is no console, but the preview server and build.py write to one.
    for stream in ("stdout", "stderr"):
        if getattr(sys, stream) is None:
            setattr(sys, stream, open(os.devnull, "w", encoding="utf-8"))
    if sys.platform == "win32":
        import ctypes
        with contextlib.suppress(OSError, AttributeError):
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
    folder = find_project()
    if folder:
        App(Project(folder)).mainloop()


if __name__ == "__main__":
    main()
