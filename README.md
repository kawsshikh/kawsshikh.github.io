# A Fully Customizable Glassmorphic Portfolio Website

A sleek, modern, and fully customizable portfolio website featuring a glassmorphism design. This project is designed for simplicity: anyone can deploy a professional portfolio by editing just one file: `data.json`.

---

## 🚀 How It Works

The entire website is data-driven. All content—from your name and bio to your work history and skills—is pulled from a single `data.json` file. This allows you to build a high-end personal brand without writing a single line of HTML or CSS.

---

## 📂 Files Overview

| File | Purpose |
| :--- | :--- |
| `index.html` | The structural backbone of the page. **Do not modify** unless you want to change the layout. |
| `styles.css` | The visual styling. All theme parameters (colors, fonts) are located in the `:root` block. |
| `scripts.js` | The engine that reads `data.json` and renders the content. **Do not modify.** |
| `data.json` | **Your only file to edit.** This is where your personal information lives. |

---

## Quickstart

### Option A: The AI Method (Recommended) 

This is the fastest way to get a perfectly formatted file.

1. Open `prompt.txt` from this repository.
2. Copy the entire prompt.
3. Paste it into your preferred AI (ChatGPT, Claude, etc.) along with your **Resume/CV**.
4. The AI will generate a perfectly structured `data.json` for you.
5. Replace the existing `data.json` in this folder with the generated version.
6. Open `index.html` in your browser — **Done!**

### Option B: Manual Editing 

Open `data.json` and fill in your details following the schema provided below.

---

##  `data.json` Schema

```jsonc
{
  "first name": "Your Name",
  "last name": "Surname",

  "contact": {
    "email": "email@example.com",        // Must include @
    "phone": "+1 (000) 000-0000",
    "location": "City, Country",
    "linkedin": "username",              // Username only (no full URL)
    "github": "username"                 // Username only (no full URL)
  },

  // Typewriter animation in the hero section. 
  // Each key is a role, the value is an array of skills.
  "position": {
    "Software Engineer": ["Python, SQL, Cloud"],
    "Data Analyst": ["Tableau, Excel, Statistics"]
  },

  // Multi-paragraph text for the About section. 
  // Use \n\n to separate paragraphs.
  "summary": "First paragraph here.\n\nSecond paragraph here.",

  // Skills grouped by category. Each key becomes a section heading.
  "skills": {
    "Programming": ["Python", "JavaScript", "C++"],
    "Tools": ["Git", "Docker", "Kubernetes"]
  },

  // Work history — displayed as a chronological timeline (newest first).
  "work_bullets": true,  // Set to false to hide responsibility descriptions
  "work_tech": true,     // Set to false to hide the tech stack per job
  "work": [
    {
      "company": "Company Name",
      "position": "Job Title",
      "duration": "Jan 2020 - Present",
      "location": "City, Country",
      "bullets": [
        "Achieved X by doing Y",
        "Improved efficiency by Z%"
      ],
      "tech stack": ["Python", "AWS", "Docker"]   // Note the space in "tech stack"
    }
  ],

  "education": [
    {
      "degree": "Master of Science in Data Science",
      "institution": "University Name",
      "GPA": 3.9
    }
  ],

  // If true, automatically imports your public GitHub repos as a project carousel.
  "git import": true,

  // Leave "url" empty ("") for a plain card; add a link to make it clickable.
  "certificates": [
    {
      "name": "AWS Certified Solutions Architect",
      "issuer": "Amazon",
      "date": "2023",
      "url": "https://..."
    }
  ]
}
```

---

## 💡 Pro-Tips

* **Visibility Toggles:** You can hide work responsibilities or tech stacks by setting `"work_bullets"` or `"work_tech"` to `false`.
* **GitHub Integration:** GitHub projects are fetched live via the GitHub API and sorted by stars. Set `"git import": false` to disable this section.
* **Dynamic Sections:** The **Certificates** section is automatically hidden if the array is empty.
* **Strict Keys:** In the `work` array, ensure you use `"tech stack"` (with a space), not `"tech_stack"`.
* **Deployment:** To host for free, upload these four files to a GitHub repository and enable **GitHub Pages** (*Settings → Pages → Deploy from branch → main*).

---

## 🎨 Customizing the Theme

All colors and fonts are controlled via CSS variables at the top of `styles.css` inside the `:root {}` block. 

| Variable | Controls |
| :--- | :--- |
| `--bg` | The main page background color |
| `--side` | The accent, sidebar, or highlight color |
| `--font-name` | The color for large headings |
| `--font-display` | The font family for headings |
| `--font-body` | The font family for body text |

---

## ⚖️ License

MIT — Feel free to use, fork, and modify this for your own personal use.