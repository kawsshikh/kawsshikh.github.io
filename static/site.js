const root = document.currentScript.dataset.root;
const $ = (id) => document.getElementById(id);
const store = {
  get(key) { try { return localStorage.getItem(key); } catch { return null; } },
  set(key, value) { try { localStorage.setItem(key, value); } catch {} },
};

// Light / dark
$("theme").addEventListener("click", () => {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = theme;
  store.set("theme", theme);
});

// Lesson menu
const sidebar = $("sidebar");
if (sidebar) {
  const toggle = (open) => {
    sidebar.classList.toggle("open", open);
    $("menu").setAttribute("aria-expanded", open);
    if (open) showCurrent();
  };
  const showCurrent = () => {
    const current = sidebar.querySelector("[aria-current]");
    if (current) sidebar.scrollTop = current.offsetTop - sidebar.clientHeight / 3;
  };
  showCurrent();
  $("menu").addEventListener("click", () => toggle(!sidebar.classList.contains("open")));
  document.addEventListener("click", (e) => {
    if (!sidebar.contains(e.target) && !$("menu").contains(e.target)) toggle(false);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && sidebar.classList.contains("open")) { toggle(false); $("menu").focus(); }
  });
}
const activeTopic = document.querySelector(".topic-links .active");
if (activeTopic) activeTopic.parentElement.scrollLeft = activeTopic.offsetLeft - 120;

// Hide the "About me" pill once that section is on screen
const pill = $("to-about");
if (pill) {
  new IntersectionObserver(([entry]) => pill.classList.toggle("hidden", entry.isIntersecting), { threshold: 0.15 })
    .observe($("about"));
}

// Message bubble
const chat = $("chat");
const chatButton = $("chat-open");
const chatForm = $("chat-form");
const chatStatus = $("chat-status");
const showChat = (open) => {
  chat.hidden = !open;
  chatButton.setAttribute("aria-expanded", open);
  (open ? chatForm.elements.name : chatButton).focus();
};
chatButton.addEventListener("click", () => showChat(chat.hidden));
document.querySelectorAll("[data-open-chat]").forEach((b) => b.addEventListener("click", () => showChat(true)));
$("chat-close").addEventListener("click", () => showChat(false));
chat.addEventListener("keydown", (e) => { if (e.key === "Escape") showChat(false); });
chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const { key, email, site } = chatForm.dataset;
  const fields = Object.fromEntries(new FormData(chatForm));
  if (!key) {  // no form service set up: hand over to the visitor's email app
    location.href = `mailto:${email}?subject=${encodeURIComponent(`Message from ${fields.name} via ${site}`)}`
      + `&body=${encodeURIComponent(fields.message)}`;
    return;
  }
  const send = chatForm.querySelector("[type=submit]");
  send.disabled = true;
  chatStatus.textContent = "Sending…";
  try {
    const response = await fetch("https://api.web3forms.com/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({
        ...fields,
        botcheck: fields.botcheck ? true : "",
        access_key: key,
        subject: `New message from ${fields.name} via ${site}`,
        from_name: site,
        page: location.href,
      }),
    });
    const result = await response.json().catch(() => ({}));
    if (!response.ok || !result.success) throw new Error(result.message || response.statusText);
    chatForm.reset();
    chatStatus.textContent = `Thanks, ${fields.name}! Your message was sent. I'll reply to ${fields.email}.`;
  } catch {
    chatStatus.textContent = `Sorry, it didn't send. Please email me at ${email}.`;
  } finally {
    send.disabled = false;
  }
});

// Copy buttons on code
for (const pre of document.querySelectorAll("article pre")) {
  const box = document.createElement("div");
  box.className = "code-block";
  pre.replaceWith(box);
  const button = document.createElement("button");
  button.className = "copy";
  button.type = "button";
  button.textContent = "Copy";
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(pre.textContent);
      button.textContent = "Copied";
    } catch {
      button.textContent = "Copy failed";
    }
    setTimeout(() => (button.textContent = "Copy"), 1500);
  });
  box.append(pre, button);
}

// Checklists remember what's ticked in this browser
for (const box of document.querySelectorAll(".task-list-item input")) {
  const key = `check:${location.pathname}:${box.closest("li").textContent.trim().slice(0, 80)}`;
  const saved = store.get(key);
  if (saved !== null) box.checked = saved === "1";
  box.addEventListener("change", () => store.set(key, box.checked ? "1" : "0"));
}

// Search
const input = $("search");
const results = $("results");
let loading;
const loadIndex = () => (loading ??= new Promise((resolve, reject) => {
  const script = document.createElement("script");
  script.src = `${root}_static/search-index.js`;
  script.onload = () => resolve(window.SEARCH_INDEX);
  script.onerror = () => { loading = undefined; reject(new Error("index failed to load")); };
  document.head.append(script);
}));

function find(index, query) {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  return index
    .map((page) => {
      const title = page.t.toLowerCase();
      const text = `${page.c} ${page.x}`.toLowerCase();
      let score = 0;
      for (const word of words) {
        const inTitle = title.includes(word);
        const count = text.split(word).length - 1;
        if (!inTitle && !count) return null;
        score += (inTitle ? 50 : 0) + Math.min(count, 20);
      }
      return { page, score, at: page.x.toLowerCase().indexOf(words[0]) };
    })
    .filter(Boolean)
    .sort((a, b) => b.score - a.score)
    .slice(0, 8);
}

function message(text) {
  const p = document.createElement("p");
  p.textContent = text;
  results.replaceChildren(p);
}

async function search() {
  const query = input.value.trim();
  results.hidden = !query;
  if (!query) return;
  let index;
  try { index = await loadIndex(); } catch { return message("Search couldn't load. Try again."); }
  if (query !== input.value.trim()) return;
  const found = find(index, query);
  if (!found.length) return message(`No lessons match "${query}".`);
  results.replaceChildren(...found.map(({ page, at }) => {
    const link = document.createElement("a");
    link.href = root + page.u;
    link.textContent = page.t;
    const detail = document.createElement("small");
    const start = Math.max(0, at - 40);
    detail.textContent = `${page.c}: ${start ? "…" : ""}${page.x.slice(start, start + 110)}…`;
    link.append(detail);
    return link;
  }));
}
input.addEventListener("focus", () => loadIndex().catch(() => {}));
input.addEventListener("input", search);
document.querySelector(".search").addEventListener("keydown", (e) => {
  const links = [...results.querySelectorAll("a")];
  const i = links.indexOf(document.activeElement);
  if (e.key === "Escape") { results.hidden = true; input.focus(); }
  else if (e.key === "Enter" && document.activeElement === input && links[0]) links[0].click();
  else if (e.key === "ArrowDown" && links.length) { e.preventDefault(); links[Math.min(i + 1, links.length - 1)].focus(); }
  else if (e.key === "ArrowUp" && i >= 0) { e.preventDefault(); (links[i - 1] || input).focus(); }
});
document.addEventListener("click", (e) => {
  if (!e.target.closest(".search")) results.hidden = true;
});
