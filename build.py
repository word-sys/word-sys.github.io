#!/usr/bin/env python3
"""Generate the static portfolio pages from projects.json."""

import html
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
PROJECTS_FILE = ROOT / "projects.json"
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
AUTHOR_AVATAR = "https://avatars.githubusercontent.com/u/149316539?v=4"
AUTHOR_NAME = "Barın Güzeldemirci"


def escape(value: str) -> str:
    return html.escape(value, quote=True)


def project_link(project: dict[str, Any], prefix: str = "") -> str:
    return f'{prefix}projects/{escape(project["slug"])}/'


def action_link(label: str, url: str, style: str = "") -> str:
    class_name = f"button {style}".strip()
    return (
        f'<a class="{class_name}" href="{escape(url)}" '
        'target="_blank" rel="noopener noreferrer">'
        f"{escape(label)}</a>"
    )


def badges(project: dict[str, Any]) -> str:
    return (
        '<div class="badges">'
        f'<span class="badge">{escape(project["category"])}</span>'
        f'<span class="badge badge-muted">{escape(project["language"])}</span>'
        "</div>"
    )


def page(title: str, description: str, body: str, stylesheet: str, script: str = "") -> str:
    script_tag = f'<script src="{escape(script)}" defer></script>' if script else ""
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="description" content="{escape(description)}">
  <title>{escape(title)}</title>
  <link rel="stylesheet" href="{escape(stylesheet)}">
  {script_tag}
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="site-header-inner">
      <a class="brand" href="{("../../" if script == "" else "")}index.html" aria-label="{AUTHOR_NAME} (@word-sys) home">
        <img class="brand-avatar" src="{AUTHOR_AVATAR}" alt="" width="36" height="36">
        <span class="brand-copy">
          <span class="brand-name">{AUTHOR_NAME}</span>
          <span class="brand-handle">@word-sys</span>
        </span>
      </a>
      <nav class="site-nav" aria-label="Main navigation">
        <a href="{("../../" if script == "" else "")}index.html#projects">Projects</a>
        <a href="https://github.com/word-sys" target="_blank" rel="noopener noreferrer">GitHub</a>
      </nav>
    </div>
  </header>
  {body}
  <footer class="site-footer">
    <div class="page-width footer-inner">
      <span>(c) word-sys</span>
      <a href="https://github.com/word-sys" target="_blank" rel="noopener noreferrer">Find me on GitHub</a>
    </div>
  </footer>
</body>
</html>
"""


def render_card(project: dict[str, Any]) -> str:
    search_text = " ".join(
        [project["name"], project["category"], project["language"], project["summary"]]
    ).lower()
    source_label = "Flathub" if project.get("flathub") else "GitHub"
    source_url = project["flathub"]["url"] if project.get("flathub") else project["repo"]
    icon = (
        f'<img class="card-icon" src="{escape(project["icon"])}" alt="" loading="lazy">'
        if project.get("icon")
        else ""
    )
    return f"""<article class="project-card" data-search="{escape(search_text)}">
  <div class="card-heading">
    <div class="card-title">{icon}<h3><a href="{project_link(project)}">{escape(project["name"])}</a></h3></div>
    <span class="card-language">{escape(project["language"])}</span>
  </div>
  <p>{escape(project["summary"])}</p>
  {badges(project)}
  <div class="card-links">
    <a href="{project_link(project)}">Project details <span aria-hidden="true">&gt;</span></a>
    <a class="contributor-card-link" href="{project_link(project)}#contributors">{len(project["contributors"])} { "contributor" if len(project["contributors"]) == 1 else "contributors" }</a>
    <a href="{escape(source_url)}" target="_blank" rel="noopener noreferrer">{source_label}</a>
  </div>
</article>"""


def render_home(projects: list[dict[str, Any]]) -> str:
    cards = "\n".join(render_card(project) for project in projects)
    body = f"""<main id="main" class="page-width main-content">
  <section class="intro-panel" aria-labelledby="intro-title">
    <div class="intro-copy">
      <p class="eyebrow">Independent software projects</p>
      <h1 id="intro-title">Hello, I'm {AUTHOR_NAME}.</h1>
      <p>I build practical software for Linux desktops, system administration, graphics, and everyday workflows. Browse the projects below for a longer overview, setup notes, and download links.</p>
      <a class="button button-primary" href="#projects">Browse all projects</a>
    </div>
    <aside class="intro-note">
      <span class="note-label">Project index</span>
      <strong>{len(projects)} projects</strong>
      <span>Open source | Built with care</span>
    </aside>
  </section>

  <section id="projects" class="projects-section" aria-labelledby="projects-title">
    <div class="section-heading">
      <div>
        <p class="eyebrow">The work</p>
        <h2 id="projects-title">Projects</h2>
      </div>
      <label class="search-wrap" for="project-search">
        <span>Find a project</span>
        <input id="project-search" type="search" placeholder="Search by name, language, or topic" autocomplete="off">
      </label>
    </div>
    <p id="project-count" class="project-count" aria-live="polite">{len(projects)} projects</p>
    <div id="project-grid" class="project-grid">
      {cards}
    </div>
    <p id="no-results" class="no-results" hidden>No projects match that search. Try another word.</p>
  </section>
</main>"""
    return page(
        "word-sys - Projects",
        "A portfolio of software projects by word-sys, with individual project pages, source links, and available downloads.",
        body,
        "assets/site.css",
        "assets/site.js",
    )


def render_project(project: dict[str, Any]) -> str:
    links = [
        action_link("View source on GitHub", project["repo"], "button-primary"),
    ]
    if project.get("release"):
        release_label = (
            "Releases & downloads"
            if project.get("releaseDownloads")
            else "GitHub Releases"
        )
        links.append(action_link(release_label, f'{project["repo"]}/releases'))
    if project.get("flathub"):
        links.append(action_link(project["flathub"]["label"], project["flathub"]["url"]))
    if project.get("pypi"):
        links.append(action_link(project["pypi"]["label"], project["pypi"]["url"]))

    feature_items = "\n".join(f"<li>{escape(item)}</li>" for item in project["features"])
    note_items = "\n".join(f"<li>{escape(item)}</li>" for item in project["notes"])
    detail_sections = []
    for section in project["detailSections"]:
        paragraph = (
            f'<p>{escape(section["paragraph"])}</p>'
            if section.get("paragraph")
            else ""
        )
        items = ""
        if section.get("items"):
            list_items = "\n".join(
                f"<li>{escape(item)}</li>" for item in section["items"]
            )
            items = f'<ul class="feature-list">{list_items}</ul>'
        detail_sections.append(
            f"""<section class="guide-section">
  <h3>{escape(section["title"])}</h3>
  {paragraph}
  {items}
</section>"""
        )
    screenshots = ""
    if project.get("screenshots"):
        gallery_items = "\n".join(
            f"""<figure class="gallery-item">
  <a href="{escape(image["src"])}" target="_blank" rel="noopener noreferrer">
    <img src="{escape(image["src"])}" alt="{escape(image["alt"])}" loading="lazy">
  </a>
  <figcaption>{escape(image["caption"])}</figcaption>
</figure>"""
            for image in project["screenshots"]
        )
        screenshots = f"""<section class="content-panel screenshots-panel" aria-labelledby="screenshots-title">
        <h2 id="screenshots-title">Screenshots</h2>
        <div class="screenshot-gallery">{gallery_items}</div>
      </section>"""

    contributor_items = "\n".join(
        f"""<a class="contributor" href="{escape(contributor["url"])}" target="_blank" rel="noopener noreferrer">
  <img src="{escape(contributor["avatar"])}" alt="" width="34" height="34" loading="lazy">
  <span><strong>{escape(contributor["login"])}</strong><small>GitHub profile</small></span>
</a>"""
        for contributor in project["contributors"]
    )

    project_icon = (
        f'<img class="project-icon" src="{escape(project["icon"])}" alt="" width="68" height="68">'
        if project.get("icon")
        else ""
    )
    author_byline = ""
    if project["slug"] == "word-sys-pdf-editor":
        author_byline = f"""<p class="author-byline">
        <img src="{AUTHOR_AVATAR}" alt="" width="24" height="24">
        <span>Created by <strong>{AUTHOR_NAME} (@word-sys)</strong></span>
      </p>"""
    buttons = "\n".join(links)
    body = f"""<main id="main" class="page-width main-content detail-content">
  <nav class="breadcrumbs" aria-label="Breadcrumb">
    <a href="../../index.html#projects">Projects</a><span aria-hidden="true">/</span><span>{escape(project["name"])}</span>
  </nav>
  <header class="detail-heading">
    <div class="project-identity">
      {project_icon}
      <div>
      <p class="eyebrow">{escape(project["category"])}</p>
      <h1>{escape(project["name"])}</h1>
      {badges(project)}
      {author_byline}
      </div>
    </div>
    <div class="detail-actions">{buttons}</div>
  </header>
  <p class="detail-lead">{escape(project["summary"])}</p>

  <div class="detail-layout">
    <div class="detail-main">
      <section class="content-panel" aria-labelledby="overview-title">
        <h2 id="overview-title">Overview</h2>
        <p>{escape(project["description"])}</p>
      </section>
      {screenshots}
      <section class="content-panel" aria-labelledby="features-title">
        <h2 id="features-title">Highlights</h2>
        <ul class="feature-list">{feature_items}</ul>
      </section>
      <section class="content-panel" aria-labelledby="notes-title">
        <h2 id="notes-title">Project notes</h2>
        <ul class="feature-list">{note_items}</ul>
      </section>
      <section class="content-panel" aria-labelledby="guide-title">
        <h2 id="guide-title">Project guide</h2>
        {"".join(detail_sections)}
      </section>
      <section class="content-panel" aria-labelledby="start-title">
        <h2 id="start-title">Getting started</h2>
        <p>{escape(project["gettingStarted"])}</p>
        <p class="command-label">{escape(project["quickStart"]["label"])}</p>
        <pre class="command-block"><code>{escape(project["quickStart"]["command"])}</code></pre>
        <p class="readme-link">For complete setup steps and the latest technical details, see the <a href="{escape(project["repo"])}#readme" target="_blank" rel="noopener noreferrer">project README on GitHub</a>.</p>
      </section>
    </div>
    <aside class="detail-sidebar">
      <section class="sidebar-panel" aria-labelledby="availability-title">
        <h2 id="availability-title">Availability</h2>
        <p>{escape(project["availability"])}</p>
      </section>
      <section class="sidebar-panel" aria-labelledby="facts-title">
        <h2 id="facts-title">Project info</h2>
        <dl class="facts-list">
          <div><dt>Category</dt><dd>{escape(project["category"])}</dd></div>
          <div><dt>Primary language</dt><dd>{escape(project["language"])}</dd></div>
          <div><dt>Repository</dt><dd><a href="{escape(project["repo"])}" target="_blank" rel="noopener noreferrer">word-sys/{escape(project["repo"].rstrip("/").split("/")[-1])}</a></dd></div>
        </dl>
      </section>
      <section id="contributors" class="sidebar-panel" aria-labelledby="contributors-title">
        <h2 id="contributors-title">Contributors <span class="contributor-count">{len(project["contributors"])}</span></h2>
        <div class="contributor-list">{contributor_items}</div>
        <p class="contributor-source">Contributor list from GitHub.</p>
      </section>
    </aside>
  </div>
  <p class="back-link"><a href="../../index.html#projects">Back to all projects</a></p>
</main>"""
    return page(
        f'{project["name"]} - word-sys',
        project["summary"],
        body,
        "../../assets/site.css",
    )


def load_projects() -> list[dict[str, Any]]:
    projects = json.loads(PROJECTS_FILE.read_text(encoding="utf-8"))
    seen: set[str] = set()
    for project in projects:
        slug = project.get("slug", "")
        if not SLUG_PATTERN.fullmatch(slug):
            raise ValueError(f"Invalid project slug: {slug!r}")
        if slug in seen:
            raise ValueError(f"Duplicate project slug: {slug}")
        seen.add(slug)
        for field in ("name", "category", "language", "summary", "description", "features", "notes", "detailSections", "quickStart", "gettingStarted", "availability", "repo", "contributors"):
            if not project.get(field):
                raise ValueError(f"Project {slug!r} is missing {field!r}")
        if project.get("screenshots") and len(project["screenshots"]) not in (2, 4):
            raise ValueError(f"Project {slug!r} must have 2 or 4 screenshots")
        if not project["quickStart"].get("label") or not project["quickStart"].get("command"):
            raise ValueError(f"Project {slug!r} has an incomplete quick-start block")
        for section in project["detailSections"]:
            if not section.get("title") or not (section.get("paragraph") or section.get("items")):
                raise ValueError(f"Project {slug!r} has an incomplete detail section")
        for contributor in project["contributors"]:
            if not all(contributor.get(field) for field in ("login", "url", "avatar")):
                raise ValueError(f"Project {slug!r} has an incomplete contributor entry")
    return projects


def main() -> None:
    projects = load_projects()
    (ROOT / "index.html").write_text(render_home(projects), encoding="utf-8")
    for project in projects:
        output_dir = ROOT / "projects" / project["slug"]
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "index.html").write_text(render_project(project), encoding="utf-8")
    print(f"Generated index.html and {len(projects)} project pages.")


if __name__ == "__main__":
    main()
