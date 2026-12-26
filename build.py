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
INLINE_CODE_PATTERN = re.compile(r"`([^`]+)`")
AUTHOR_AVATAR = "https://avatars.githubusercontent.com/u/149316539?v=4"
AUTHOR_NAME = "Barın Güzeldemirci"
SITE_URL = "https://word-sys.github.io"
SITE_NAME = f"{AUTHOR_NAME} (@word-sys)"


def escape(value: str) -> str:
    return html.escape(value, quote=True)


def render_inline(value: str) -> str:
    parts: list[str] = []
    last = 0
    for match in INLINE_CODE_PATTERN.finditer(value):
        parts.append(escape(value[last : match.start()]))
        parts.append(f"<code>{escape(match.group(1))}</code>")
        last = match.end()
    parts.append(escape(value[last:]))
    return "".join(parts)


def strip_backticks(value: str) -> str:
    return INLINE_CODE_PATTERN.sub(r"\1", value)


def project_link(project: dict[str, Any], prefix: str = "") -> str:
    return f'{prefix}projects/{escape(project["slug"])}/'


def action_link(label: str, url: str, style: str = "") -> str:
    class_name = f"button {style}".strip()
    return (
        f'<a class="{class_name}" href="{escape(url)}" '
        'target="_blank" rel="noopener noreferrer">'
        f"{escape(label)}</a>"
    )


def distribution_label(project: dict[str, Any]) -> str:
    if project.get("flathub"):
        return "Flathub"
    if project.get("pypi"):
        return "PyPI"
    if project.get("releaseDownloads"):
        return "Packaged release"
    return "Source only"


def badges(project: dict[str, Any], include_distribution: bool = False) -> str:
    dist_badge = (
        f'<span class="badge badge-muted">{escape(distribution_label(project))}</span>'
        if include_distribution
        else ""
    )
    status_badge = (
        f'<span class="badge badge-muted">{escape(project["status"])}</span>'
        if include_distribution and project.get("status") in ("Active development", "Legacy / Mobile", "Archived")
        else ""
    )
    return (
        '<div class="badges">'
        f'<span class="badge">{escape(project["category"])}</span>'
        f'<span class="badge badge-muted">{escape(project["language"])}</span>'
        f"{dist_badge}"
        f"{status_badge}"
        "</div>"
    )


def page(
    title: str,
    description: str,
    body: str,
    stylesheet: str,
    script: str = "",
    *,
    prefix: str = "",
    canonical_url: str = "",
    og_image: str = AUTHOR_AVATAR,
    og_image_alt: str = "",
    og_type: str = "website",
    twitter_card: str = "summary",
    icon_url: str = AUTHOR_AVATAR,
) -> str:
    script_tag = f'<script src="{escape(script)}" defer></script>' if script else ""
    icon_lower = icon_url.lower()
    if icon_lower.endswith(".svg"):
        icon_type = ' type="image/svg+xml"'
    elif icon_lower.endswith(".webp"):
        icon_type = ' type="image/webp"'
    else:
        icon_type = ""
    canonical_tag = f'<link rel="canonical" href="{escape(canonical_url)}">' if canonical_url else ""
    og_url_tag = f'<meta property="og:url" content="{escape(canonical_url)}">' if canonical_url else ""
    og_image_alt_tag = f'<meta property="og:image:alt" content="{escape(og_image_alt)}">' if og_image_alt else ""
    twitter_image_alt_tag = f'<meta name="twitter:image:alt" content="{escape(og_image_alt)}">' if og_image_alt else ""
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="description" content="{escape(description)}">
  <title>{escape(title)}</title>
  <link rel="icon" href="{escape(icon_url)}"{icon_type}>
  {canonical_tag}
  <meta property="og:site_name" content="{escape(SITE_NAME)}">
  <meta property="og:type" content="{escape(og_type)}">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  {og_url_tag}
  <meta property="og:image" content="{escape(og_image)}">
  {og_image_alt_tag}
  <meta name="twitter:card" content="{escape(twitter_card)}">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(description)}">
  <meta name="twitter:image" content="{escape(og_image)}">
  {twitter_image_alt_tag}
  <link rel="stylesheet" href="{escape(stylesheet)}">
  {script_tag}
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="site-header-inner">
      <a class="brand" href="{escape(prefix)}index.html" aria-label="{AUTHOR_NAME} (@word-sys) home">
        <img class="brand-avatar" src="{AUTHOR_AVATAR}" alt="" width="36" height="36">
        <span class="brand-copy">
          <span class="brand-name">{AUTHOR_NAME}</span>
          <span class="brand-handle">@word-sys</span>
        </span>
      </a>
      <nav class="site-nav" aria-label="Main navigation">
        <a href="{escape(prefix)}index.html#featured">Featured</a>
        <a href="{escape(prefix)}index.html#projects">All projects</a>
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


def render_card(project: dict[str, Any], featured: bool = False) -> str:
    search_parts = [
        project["name"],
        project["category"],
        project["language"],
        project["status"],
        project["stack"],
        project["license"],
        project["summary"],
        project["description"],
        project["availability"],
        distribution_label(project),
        *project["features"],
        *project.get("keywords", []),
    ]
    search_text = strip_backticks(" ".join(search_parts)).lower()
    source_label = "Flathub" if project.get("flathub") else ("PyPI" if project.get("pypi") else "GitHub")
    source_url = (
        project["flathub"]["url"]
        if project.get("flathub")
        else (project["pypi"]["url"] if project.get("pypi") else project["repo"])
    )
    icon = (
        f'<img class="card-icon" src="{escape(project["icon"])}" alt="" loading="lazy">'
        if project.get("icon")
        else ""
    )
    reason = (
        f'<p class="featured-reason">{render_inline(project["featuredReason"])}</p>'
        if featured and project.get("featuredReason")
        else ""
    )
    is_packaged = bool(project.get("flathub") or project.get("pypi") or project.get("releaseDownloads"))
    return f"""<article class="project-card" data-search="{escape(search_text)}" data-language="{escape(project["language"].lower())}" data-category="{escape(project["category"].lower())}" data-packaged="{str(is_packaged).lower()}">
  <div class="card-heading">
    <div class="card-title">{icon}<h3><a href="{project_link(project)}">{escape(project["name"])}</a></h3></div>
    <span class="card-language">{escape(project["language"])}</span>
  </div>
  {reason}
  <p>{render_inline(project["summary"])}</p>
  {badges(project, include_distribution=True)}
  <div class="card-links">
    <a href="{project_link(project)}">Project details <span aria-hidden="true">&gt;</span></a>
    <a class="contributor-card-link" href="{project_link(project)}#contributors">{len(project["contributors"])} { "contributor" if len(project["contributors"]) == 1 else "contributors" }</a>
    <a href="{escape(source_url)}" target="_blank" rel="noopener noreferrer">{source_label}</a>
  </div>
</article>"""


def render_home(projects: list[dict[str, Any]]) -> str:
    featured_projects = [project for project in projects if project.get("featured")]
    featured_cards = "\n".join(render_card(project, featured=True) for project in featured_projects)
    cards = "\n".join(render_card(project) for project in projects)
    packaged_count = sum(
        1
        for project in projects
        if project.get("flathub") or project.get("pypi") or project.get("releaseDownloads")
    )
    source_only_count = len(projects) - packaged_count
    body = f"""<main id="main" class="page-width main-content">
  <section class="intro-panel" aria-labelledby="intro-title">
    <div class="intro-copy">
      <p class="eyebrow">Linux systems &amp; desktop developer</p>
      <h1 id="intro-title">Hello, I'm {AUTHOR_NAME}.</h1>
      <p>I build open-source software in Rust, Python, Go, C, C++, and Kotlin—from native GTK desktop applications and Linux system utilities to zero-dependency engines and lean Android 6.0+ apps.</p>
      <p>Creator of <a href="projects/word-sys-pdf-editor/">word-sys's PDF Editor</a> (1st place, TEKNOFEST 2025 Pardus Development Competition), the <a href="#ecosystems">PULS system suite</a>, and <a href="projects/anyconvert/">anyconvert</a> on PyPI. Open to bug reports, pull requests, and technical collaboration via <a href="https://github.com/word-sys" target="_blank" rel="noopener noreferrer">GitHub</a>.</p>
      <div class="intro-actions">
        <a class="button button-primary" href="#projects">Browse all {len(projects)} projects</a>
        <a class="button" href="#featured">Featured work</a>
        <a class="button" href="https://github.com/word-sys" target="_blank" rel="noopener noreferrer">GitHub (@word-sys)</a>
      </div>
    </div>
    <aside class="intro-note">
      <span class="note-label">Portfolio snapshot</span>
      <strong>{len(projects)} projects</strong>
      <span class="intro-note-meta">{packaged_count} packaged (Flathub, PyPI, .deb, binaries) · {source_only_count} source &amp; libraries</span>
      <span class="intro-note-meta">TEKNOFEST 2025 1st Place · Pardus</span>
    </aside>
  </section>

  <section id="featured" class="projects-section" aria-labelledby="featured-title">
    <div class="section-heading">
      <div>
        <p class="eyebrow">Start here</p>
        <h2 id="featured-title">Featured projects</h2>
      </div>
    </div>
    <p class="section-lead">Flagship applications and published packages that are ready to install or test right away.</p>
    <div id="featured-grid" class="project-grid">
      {featured_cards}
    </div>
  </section>

  <section id="ecosystems" class="projects-section" aria-labelledby="ecosystems-title">
    <div class="section-heading">
      <div>
        <p class="eyebrow">How the work connects</p>
        <h2 id="ecosystems-title">Project suites &amp; core engines</h2>
      </div>
    </div>
    <p class="section-lead">Several repositories share components or belong to a common toolkit.</p>
    <div class="suite-grid">
      <article class="suite-card">
        <h3>PULS System Suite</h3>
        <p><a href="projects/puls/">PULS</a> (terminal) and <a href="projects/puls-g3/">PULS-G3</a> (GTK3) handle live Linux monitoring and services, paired with <a href="projects/puls-diskinfo/">PULS DiskInfo</a> for S.M.A.R.T. drive health and <a href="projects/puls-kernel-mgr/">PULS Kernel/GRUB Manager</a> for boot recovery.</p>
      </article>
      <article class="suite-card">
        <h3>Document &amp; PDF Stack</h3>
        <p><a href="projects/word-sys-pdf-editor/">word-sys's PDF Editor</a> delivers full desktop editing, OCR, forms, and signing on Flathub, bundling <a href="projects/anyconvert/">anyconvert</a> (also on PyPI) for standalone document conversion.</p>
      </article>
      <article class="suite-card">
        <h3>Zero-Dependency Engines</h3>
        <p><a href="projects/zerovg/">ZeroVG</a> (2D vector graphics in <code>no_std</code> Rust), <a href="projects/ffpix/">ffpix</a> (streaming image pipeline for Rust, C, and Wasm), and <a href="projects/nanovec/">nanovec</a> (embedded vector database in C).</p>
      </article>
      <article class="suite-card">
        <h3>Android &amp; Legacy Mobile</h3>
        <p><a href="projects/corsac/">Corsac</a> (Firefox ESR 153 GeckoView browser for Android 6.0+) and <a href="projects/saker-mail/">Saker Mail</a> (Google-free plain-XML email fork), alongside the archived <a href="projects/maxmail/">MaxMail</a> for BlackBerry OS 7.</p>
      </article>
    </div>
  </section>

  <section id="projects" class="projects-section" aria-labelledby="projects-title">
    <div class="section-heading">
      <div>
        <p class="eyebrow">Complete index</p>
        <h2 id="projects-title">All projects</h2>
      </div>
      <label class="search-wrap" for="project-search">
        <span>Find a project <span class="search-hint">(press / to search)</span></span>
        <input id="project-search" type="search" placeholder="Search by name, language, or feature (e.g. pdf, rust, gtk4)" autocomplete="off">
      </label>
    </div>
    <div class="filter-bar" role="group" aria-label="Filter projects">
      <button type="button" class="filter-chip" data-filter="all" aria-pressed="true">All ({len(projects)})</button>
      <button type="button" class="filter-chip" data-filter="packaged" aria-pressed="false">Packaged ({packaged_count})</button>
      <button type="button" class="filter-chip" data-filter="lang:rust" aria-pressed="false">Rust</button>
      <button type="button" class="filter-chip" data-filter="lang:python" aria-pressed="false">Python</button>
      <button type="button" class="filter-chip" data-filter="lang:c,c++" aria-pressed="false">C / C++</button>
      <button type="button" class="filter-chip" data-filter="lang:go" aria-pressed="false">Go</button>
      <button type="button" class="filter-chip" data-filter="category:legacy &amp; mobile" aria-pressed="false">Mobile</button>
    </div>
    <p id="project-count" class="project-count" aria-live="polite">{len(projects)} projects</p>
    <div id="project-grid" class="project-grid">
      {cards}
    </div>
    <p id="no-results" class="no-results" hidden>No projects match that search. Try another word.</p>
  </section>
</main>"""
    return page(
        f"{AUTHOR_NAME} (@word-sys) - Open-Source Projects",
        "Open-source portfolio of Barın Güzeldemirci (@word-sys): Linux desktop apps, system administration tools, graphics libraries, document engines, and Android 6.0+ apps in Rust, Python, Go, C, C++, and Kotlin.",
        body,
        "assets/site.css",
        "assets/site.js",
        canonical_url=f"{SITE_URL}/",
        og_image=AUTHOR_AVATAR,
        og_image_alt=f"{AUTHOR_NAME} (@word-sys) avatar",
        og_type="website",
        twitter_card="summary",
        icon_url=AUTHOR_AVATAR,
    )


def render_project(project: dict[str, Any], projects_by_slug: dict[str, dict[str, Any]]) -> str:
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

    feature_items = "\n".join(f"<li>{render_inline(item)}</li>" for item in project["features"])
    notes_panel = ""
    if project.get("notes"):
        note_items = "\n".join(f"<li>{render_inline(item)}</li>" for item in project["notes"])
        notes_panel = f"""<section class="content-panel" aria-labelledby="notes-title">
        <h2 id="notes-title">Project notes</h2>
        <ul class="feature-list">{note_items}</ul>
      </section>"""
    detail_sections = []
    for section in project["detailSections"]:
        paragraph = (
            f'<p>{render_inline(section["paragraph"])}</p>'
            if section.get("paragraph")
            else ""
        )
        items = ""
        if section.get("items"):
            list_items = "\n".join(
                f"<li>{render_inline(item)}</li>" for item in section["items"]
            )
            items = f'<ul class="feature-list">{list_items}</ul>'
        code_block = (
            f'<pre class="command-block"><code>{escape(section["code"])}</code></pre>'
            if section.get("code")
            else ""
        )
        detail_sections.append(
            f"""<section class="guide-section">
  <h3>{escape(section["title"])}</h3>
  {paragraph}
  {items}
  {code_block}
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
    author_byline = f"""<p class="author-byline">
        <img src="{AUTHOR_AVATAR}" alt="" width="24" height="24">
        <span>Created by <strong>{AUTHOR_NAME} (@word-sys)</strong></span>
      </p>"""
    license_row = (
        f'<div><dt>License</dt><dd>{escape(project["license"])}</dd></div>'
        if project.get("license")
        else ""
    )
    related_panel = ""
    if project.get("related"):
        related_items = "\n".join(
            f"""<a class="related-link" href="../{escape(slug)}/">
  <strong>{escape(projects_by_slug[slug]["name"])}</strong>
  <small>{escape(projects_by_slug[slug]["category"])} · {escape(projects_by_slug[slug]["language"])}</small>
</a>"""
            for slug in project["related"]
        )
        related_panel = f"""<section id="related-projects" class="sidebar-panel" aria-labelledby="related-title">
        <h2 id="related-title">Related projects</h2>
        <div class="related-list">{related_items}</div>
      </section>"""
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
  <p class="detail-lead">{render_inline(project["summary"])}</p>

  <div class="detail-layout">
    <div class="detail-main">
      <section class="content-panel" aria-labelledby="overview-title">
        <h2 id="overview-title">Overview</h2>
        <p>{render_inline(project["description"])}</p>
      </section>
      {screenshots}
      <section class="content-panel" aria-labelledby="features-title">
        <h2 id="features-title">Highlights</h2>
        <ul class="feature-list">{feature_items}</ul>
      </section>
      {notes_panel}
      <section class="content-panel" aria-labelledby="guide-title">
        <h2 id="guide-title">Project guide</h2>
        {"".join(detail_sections)}
      </section>
      <section class="content-panel" aria-labelledby="start-title">
        <h2 id="start-title">Getting started</h2>
        <p>{render_inline(project["gettingStarted"])}</p>
        <p class="command-label">{escape(project["quickStart"]["label"])}</p>
        <pre class="command-block"><code>{escape(project["quickStart"]["command"])}</code></pre>
        <p class="readme-link">For complete setup steps and the latest technical details, see the <a href="{escape(project["repo"])}#readme" target="_blank" rel="noopener noreferrer">project README on GitHub</a>.</p>
      </section>
    </div>
    <aside class="detail-sidebar">
      <section class="sidebar-panel" aria-labelledby="availability-title">
        <h2 id="availability-title">Availability</h2>
        <p>{render_inline(project["availability"])}</p>
      </section>
      <section class="sidebar-panel" aria-labelledby="facts-title">
        <h2 id="facts-title">Project info</h2>
        <dl class="facts-list">
          <div><dt>Status</dt><dd>{escape(project["status"])}</dd></div>
          <div><dt>Distribution</dt><dd>{escape(distribution_label(project))}</dd></div>
          <div><dt>Stack</dt><dd>{escape(project["stack"])}</dd></div>
          <div><dt>Category</dt><dd>{escape(project["category"])}</dd></div>
          <div><dt>Language</dt><dd>{escape(project["language"])}</dd></div>
          {license_row}
          <div><dt>Repository</dt><dd><a href="{escape(project["repo"])}" target="_blank" rel="noopener noreferrer">word-sys/{escape(project["repo"].rstrip("/").split("/")[-1])}</a></dd></div>
        </dl>
      </section>
      {related_panel}
      <section id="contributors" class="sidebar-panel" aria-labelledby="contributors-title">
        <h2 id="contributors-title">Contributors <span class="contributor-count">{len(project["contributors"])}</span></h2>
        <div class="contributor-list">{contributor_items}</div>
        <p class="contributor-source">Contributor list from GitHub.</p>
      </section>
    </aside>
  </div>
  <p class="back-link"><a href="../../index.html#projects">Back to all projects</a></p>
</main>"""
    if project.get("screenshots"):
        og_image = project["screenshots"][0]["src"]
        og_image_alt = project["screenshots"][0]["alt"]
        twitter_card = "summary_large_image"
    else:
        og_image = AUTHOR_AVATAR
        og_image_alt = f"{AUTHOR_NAME} (@word-sys) avatar"
        twitter_card = "summary"
    icon_url = project.get("icon") or AUTHOR_AVATAR
    return page(
        f'{project["name"]} - word-sys',
        strip_backticks(project["summary"]),
        body,
        "../../assets/site.css",
        "../../assets/site.js",
        prefix="../../",
        canonical_url=f'{SITE_URL}/projects/{project["slug"]}/',
        og_image=og_image,
        og_image_alt=og_image_alt,
        og_type="website",
        twitter_card=twitter_card,
        icon_url=icon_url,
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
        for field in ("name", "category", "language", "status", "stack", "license", "summary", "description", "features", "detailSections", "quickStart", "gettingStarted", "availability", "repo", "contributors"):
            if not project.get(field):
                raise ValueError(f"Project {slug!r} is missing {field!r}")
        for image in project.get("screenshots", []):
            if not all(image.get(field) for field in ("src", "alt", "caption")):
                raise ValueError(f"Project {slug!r} has an incomplete screenshot entry")
        if not project["quickStart"].get("label") or not project["quickStart"].get("command"):
            raise ValueError(f"Project {slug!r} has an incomplete quick-start block")
        for section in project["detailSections"]:
            if not section.get("title") or not (section.get("paragraph") or section.get("items") or section.get("code")):
                raise ValueError(f"Project {slug!r} has an incomplete detail section")
        for contributor in project["contributors"]:
            if not all(contributor.get(field) for field in ("login", "url", "avatar")):
                raise ValueError(f"Project {slug!r} has an incomplete contributor entry")
    for project in projects:
        for related_slug in project.get("related", []):
            if related_slug == project["slug"] or related_slug not in seen:
                raise ValueError(f"Project {project['slug']!r} has invalid related slug {related_slug!r}")
    return projects


def render_sitemap(projects: list[dict[str, Any]]) -> str:
    urls = [f"{SITE_URL}/"] + [
        f'{SITE_URL}/projects/{project["slug"]}/' for project in projects
    ]
    entries = "\n".join(f"  <url>\n    <loc>{escape(url)}</loc>\n  </url>" for url in urls)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )


def render_robots() -> str:
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"


def main() -> None:
    projects = load_projects()
    projects_by_slug = {project["slug"]: project for project in projects}
    (ROOT / "index.html").write_text(render_home(projects), encoding="utf-8")
    for project in projects:
        output_dir = ROOT / "projects" / project["slug"]
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "index.html").write_text(render_project(project, projects_by_slug), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(render_sitemap(projects), encoding="utf-8")
    (ROOT / "robots.txt").write_text(render_robots(), encoding="utf-8")
    print(f"Generated index.html, {len(projects)} project pages, sitemap.xml, and robots.txt.")


if __name__ == "__main__":
    main()
