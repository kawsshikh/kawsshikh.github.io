const headerElement = document.getElementById("headerElement");
const writingSpeed = 100;
const deletingSpeed = 50;
const cursorEl = document.getElementById("cursor");

//  HEADER  
function processHeader(data) {
    if (!headerElement) return;
    headerElement.innerHTML = `
        <div id="name" class="logo">${data["first name"] || 'YOUR FIRST NAME'}</div>
        <nav id="main-nav">
            <ul>
                ${data["summary"]        ? '<li><a href="#about">About</a></li>'        : ''}
                ${data["skills"]         ? '<li><a href="#skills">Skills</a></li>'      : ''}
                ${data["work"]           ? '<li><a href="#work">Work</a></li>'          : ''}
                ${data["git import"]     ? '<li><a href="#projects">Projects</a></li>'  : ''}
                ${data["certificates"]?.length ? '<li><a href="#certificates">Certificates</a></li>' : ''}
                ${data["contact"]        ? '<li><a href="#contact">Contact</a></li>'    : ''}
            </ul>
        </nav>
        <div class="hamburger" id="hamburger-toggle">
            <i class="fa-solid fa-bars"></i>
            <i class="fa-solid fa-x"></i>
        </div>`;
    initMobileMenu();
}

function initMobileMenu() {
    const hamburger = document.getElementById('hamburger-toggle');
    const nav = document.getElementById('main-nav');
    const headerContainer = document.getElementById('headerElement');
    document.querySelectorAll('nav ul li a').forEach(link => {
        link.addEventListener('click', () => {
            nav.classList.remove('nav-active');
            headerContainer.classList.remove('menu-open');
        });
    });
    hamburger.addEventListener('click', () => {
        nav.classList.toggle('nav-active');
        headerContainer.classList.toggle('menu-open');
    });
}

//  TYPEWRITER 
async function typeWriter(text) {
    const el = document.getElementById("typeWrite");
    if (!el) return;
    if (cursorEl) cursorEl.classList.add('typing');
    for (let i = 0; i <= text.length; i++) { el.textContent = text.slice(0, i); await pause(writingSpeed); }
    if (cursorEl) cursorEl.classList.remove('typing');
    await pause(2500);
    if (cursorEl) cursorEl.classList.add('typing');
    for (let i = text.length; i >= 0; i--) { el.textContent = text.slice(0, i); await pause(deletingSpeed); }
    if (cursorEl) cursorEl.classList.remove('typing');
}

async function processPosition(positionData) {
    const techEl = document.getElementById("tech");
    if (!positionData || !techEl) return;
    while (true) {
        for (const [role, skillsArray] of Object.entries(positionData)) {
            const skills = (Array.isArray(skillsArray) ? skillsArray[0] : skillsArray).split(',').map(s => s.trim());
            techEl.innerHTML = skills.map(s => `<span class="tech-pill">${s}</span>`).join('');
            await typeWriter(role+'...');
            await pause(500);
        }
    }
}

function pause(ms) { return new Promise(r => setTimeout(r, ms)); }

//  NAMES
function getNames(data) {
    const nameEl = document.getElementById("name");
    const fullEl = document.getElementById("fullname");
    if (nameEl && data["first name"]) nameEl.textContent = data["first name"];
    function update() {
        if (fullEl) fullEl.textContent = (window.innerWidth <= 450
            ? `${data["first name"] || 'First Name'},`
            : `${data["first name"] || 'First Name'} ${data["last name"] || 'Last Name'},`).trim();
    }
    update();
    window.addEventListener('resize', update);
}

//  CONTACTS
function getContacts(contacts) {
    if (!contacts) return;
    const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val || ''; };
    set('email-hero', contacts.email);
    set('phone-hero', contacts.phone);
    set('location-hero', contacts.location);
    const emailLink = document.getElementById('email-link');
    if (emailLink && contacts.email) emailLink.href = `mailto:${contacts.email}`;
    const li = document.getElementById('linkedin');
    if (li && contacts.linkedin) li.href = `https://linkedin.com/in/${contacts.linkedin}`;
    const gh = document.getElementById('github');
    if (gh && contacts.github) gh.href = `https://github.com/${contacts.github}`;

    set('contact-email-val', contacts.email);
    set('contact-phone-val', contacts.phone);
    set('contact-location-val', contacts.location);
    set('contact-linkedin-val', `linkedin.com/in/${contacts.linkedin || ''}`);
    set('contact-github-val', `github.com/${contacts.github || ''}`);

    const contactEmailLink = document.getElementById('contact-email-link');
    if (contactEmailLink && contacts.email) contactEmailLink.href = `mailto:${contacts.email}`;
    const contactLinkedin = document.getElementById('contact-linkedin-link');
    if (contactLinkedin && contacts.linkedin) contactLinkedin.href = `https://linkedin.com/in/${contacts.linkedin}`;
    const contactGithub = document.getElementById('contact-github-link');
    if (contactGithub && contacts.github) contactGithub.href = `https://github.com/${contacts.github}`;

    // mobile: tap #address panel to expand/collapse contact labels
    const addressEl = document.getElementById('address');
    if (addressEl) {
        addressEl.addEventListener('click', (e) => {
            // passthrough: let anchor clicks through without toggling
            if (e.target.closest('a')) return;
            if (window.innerWidth <= 768) addressEl.classList.toggle('expanded');
        });
        // collapse: close when tapping outside the panel
        document.addEventListener('click', (e) => {
            if (window.innerWidth <= 768 && !addressEl.contains(e.target)) {
                addressEl.classList.remove('expanded');
            }
        });
    }
}


//  SUMMARY  
function getSummary(summary) {
    const el = document.getElementById("summary");
    if (!el || !summary) return;
    const paragraphs = summary.split('\n\n');
    el.innerHTML = paragraphs.map(p => `<p>${p.replace(/\n/g, '<br>')}</p>`).join('');
}

//  SKILLS  ─
function processSkills(skills) {
    const el = document.getElementById("skills-list");
    if (!el || !skills) return;
    el.innerHTML = Object.entries(skills).map(([heading, arr]) => `
        <div class="skill-item">
            <div class="skill-head">${heading}</div>
            <div class="skills">${(Array.isArray(arr) ? arr : []).map(s => `<span class="skill-pill">${s}</span>`).join('')}</div>
        </div>`).join('');
}

//  WORK EXPERIENCE ─
function processWork(work, bullets, tech) {
    const el = document.getElementById("work-list");
    if (!el || !Array.isArray(work)) return;

    el.innerHTML = work.map((item, i) => `
        <div class="work-item" style="--i:${i}">
            <div class="work-header">
                <div class="work-meta">
                    <div class="work-company">${item.company || ''}</div>
                    <div class="work-position">${item.position || ''}</div>
                </div>
                <div class="work-right">
                    <div class="work-duration">${item.duration || ''}</div>
                    ${item.location ? `<div class="work-location">${item.location}</div>` : ''}
                </div>
            </div>

            ${bullets && item.bullets && item.bullets.length ? `
                <ul class="work-bullets">
                    ${item.bullets.map(b => `<li>${b}</li>`).join('')}
                </ul>` : ''
            }

            ${tech ? `
                <div class="work-stack">
                    ${(item["tech stack"] || item["tech_stack"] || [])
                        .map(s => `<span class="tech-pill">${s}</span>`).join('')}
                </div>` : ''
            }
        </div>`).join('');
}

//  EDUCATION ─
function processEducation(education) {
    const el = document.getElementById("education");
    if (!el || !Array.isArray(education)) return;
    el.innerHTML = education.map(item => `
        <div class="edu-item">
            <div class="edu-icon"><i class="fa-solid fa-graduation-cap"></i></div>
            <div class="edu-body">
                <h3 class="edu-degree">${item.degree || ''}</h3>
                <p class="edu-inst">${item.institution || ''}</p>
                <span class="edu-gpa">GPA: ${item.GPA || ''}</span>
            </div>
        </div>`).join('');
}

//  CERTIFICATES ─
function processCertificates(certificates) {
    const section = document.getElementById("certificates");
    const grid = document.getElementById("cert-grid");
    if (!section || !grid) return;
    if (!Array.isArray(certificates) || certificates.length === 0) {
        section.style.display = 'none';
        return;
    }
    section.style.display = '';
    grid.innerHTML = certificates.map(cert => {
        const tag = cert.url ? 'a' : 'div';
        const href = cert.url ? `href="${cert.url}" target="_blank"` : '';
        return `
        <${tag} class="cert-card" ${href}>
            <div class="cert-icon"><i class="fa-solid fa-certificate"></i></div>
            <div class="cert-body">
                <span class="cert-name">${cert.name || 'Certificate'}</span>
                <span class="cert-issuer">${cert.issuer || ''}</span>
                ${cert.date ? `<span class="cert-date">${cert.date}</span>` : ''}
            </div>
        </${tag}>`;
    }).join('');
}

//  GITHUB CAROUSEL ─
const COLS = 3;
const ROWS = 3;
let carouselPage = 0;
let carouselData = [];

function getCardsPerPage() {
    return window.innerWidth <= 768 ? 1 : COLS * ROWS;
}

function renderCarousel() {
    const track = document.getElementById("carousel-track");
    const dots  = document.getElementById("carousel-dots");
    const loading = document.getElementById("projects-loading");
    if (!track || !carouselData.length) return;
    if (loading) loading.style.display = 'none';

    const perPage = getCardsPerPage();
    const totalPages = Math.ceil(carouselData.length / perPage);
    carouselPage = Math.max(0, Math.min(carouselPage, totalPages - 1));

    const start = carouselPage * perPage;
    const visible = carouselData.slice(start, start + perPage);
    const isMobile = window.innerWidth <= 768;
    const gridCols = isMobile ? 1 : COLS;

    track.style.gridTemplateColumns = `repeat(${gridCols}, 1fr)`;
    track.innerHTML = visible.map(repo => `
        <div class="git-card">
            <div class="git-card-top">
                <div class="git-name">${repo.name || ''}</div>
                ${repo.language ? `<span class="git-lang">${repo.language}</span>` : ''}
            </div>
            <p class="git-desc">${repo.description || 'No description provided.'}</p>
            <div class="git-card-footer">
                <span class="git-stat"><i class="fa-regular fa-star"></i> ${repo.stargazers_count || 0}</span>
                <span class="git-stat"><i class="fa-solid fa-code-fork"></i> ${repo.forks_count || 0}</span>
                <a class="git-link" href="${repo.html_url}" target="_blank">View Repo <i class="fa-solid fa-arrow-up-right-from-square"></i></a>
            </div>
        </div>`).join('');

    dots.innerHTML = Array.from({length: totalPages}, (_, i) =>
        `<button class="dot ${i === carouselPage ? 'active' : ''}" data-page="${i}" aria-label="Page ${i+1}"></button>`
    ).join('');
    dots.querySelectorAll('.dot').forEach(d => d.addEventListener('click', () => {
        carouselPage = +d.dataset.page; renderCarousel();
    }));

    document.getElementById('carousel-prev').style.opacity = carouselPage === 0 ? '0.3' : '1';
    document.getElementById('carousel-next').style.opacity = carouselPage >= totalPages - 1 ? '0.3' : '1';
}

async function processGit(username) {
    const loading = document.getElementById("projects-loading");
    const section = document.getElementById("projects");
    try {
        const res = await fetch(`https://api.github.com/users/${username}/repos?per_page=100&sort=updated`);
        // ratelimit: show friendly message instead of hiding section
        if (res.status === 403) {
            if (loading) loading.textContent = 'GitHub API rate limit reached. Please try again later.';
            return;
        }
        if (!res.ok) throw new Error();
        carouselData = await res.json();
        carouselData = carouselData.filter(r => !r.fork).sort((a, b) => b.stargazers_count - a.stargazers_count);
        if (!carouselData.length) {
            if (section) section.style.display = 'none';
            return;
        }
        renderCarousel();
        // resize: only attach after data is ready to prevent early crash
        window.addEventListener('resize', renderCarousel);
        document.getElementById('carousel-prev').addEventListener('click', () => {
            if (carouselPage > 0) { carouselPage--; renderCarousel(); }
        });
        document.getElementById('carousel-next').addEventListener('click', () => {
            const perPage = getCardsPerPage();
            if (carouselPage < Math.ceil(carouselData.length / perPage) - 1) { carouselPage++; renderCarousel(); }
        });
    } catch {
        if (section) section.style.display = 'none';
    }
}

//  LOAD  
async function loadData() {
    try {
        const res = await fetch('./data.json');
        const data = await res.json();
        processHeader(data);
        getNames(data);
        getContacts(data["contact"]);
        getSummary(data["summary"]);
        processSkills(data["skills"]);
        processWork(data["work"], data["work_bullet"], data["work_tech"]);
        processEducation(data["education"]);
        processCertificates(data["certificates"]);
        if (data["position"]) processPosition(data["position"]);
        if (data["git import"] && data['contact']?.['github']) {
            await processGit(data['contact']['github']);
        } else {
            const projectsSection = document.getElementById("projects");
            if (projectsSection) projectsSection.style.display = 'none';
        }
    } catch (err) {
        console.error(err);
    }
}

loadData();
