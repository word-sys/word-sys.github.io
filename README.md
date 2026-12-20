# word-sys website

A small, static portfolio for word-sys projects. The site has no runtime dependencies and is ready to publish with GitHub Pages from the repository root.

## Editing project information

Project metadata (`status`, `stack`, `featured`, `related`, optional `license` and `notes`), descriptions, detail sections, quick-start commands, screenshots (1 or more), and links live in [`projects.json`](./projects.json). Inline backtick spans like `` `command` `` are rendered as `<code>` elements on generated pages. After changing the data, regenerate the home page and individual project pages:

```sh
python3 build.py
```

The generated site (including `sitemap.xml`, `robots.txt`, and Open Graph/Twitter card metadata) is committed alongside its source, so GitHub Pages can serve it directly from the `main` branch without a build workflow. Shared layout and responsive styles are in [`assets/site.css`](./assets/site.css); the home page's project search is in [`assets/site.js`](./assets/site.js).
The color theme follows the visitor's operating-system preference automatically, including dark mode.

## Project links

Every project page links to its source repository. Where a project publishes releases, the page links to its GitHub Releases page; the PDF editor also links to Flathub, and anyconvert links to PyPI. Projects without packaged downloads point visitors to their source and setup instructions instead.
