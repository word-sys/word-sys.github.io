"use strict";

// --- Home page search, filter chips, keyboard shortcut, and URL sync ---
const searchInput = document.querySelector("#project-search");
const projectCards = Array.from(document.querySelectorAll("#project-grid .project-card"));
const projectCount = document.querySelector("#project-count");
const noResults = document.querySelector("#no-results");
const filterChips = Array.from(document.querySelectorAll(".filter-chip"));

if (searchInput && projectCount && noResults) {
  const totalCount = projectCards.length;
  const validFilters = new Set(filterChips.map((chip) => chip.dataset.filter));
  let activeFilter = "all";

  const matchesFilter = (card, filter) => {
    if (filter === "all") return true;
    if (filter === "packaged") return card.dataset.packaged === "true";
    if (filter.startsWith("lang:")) {
      const allowed = filter.slice(5).split(",");
      return allowed.includes((card.dataset.language || "").toLowerCase());
    }
    if (filter.startsWith("category:")) {
      return (card.dataset.category || "").toLowerCase() === filter.slice(9);
    }
    return true;
  };

  const setActiveChip = (filter) => {
    activeFilter = validFilters.has(filter) ? filter : "all";
    for (const chip of filterChips) {
      chip.setAttribute("aria-pressed", String(chip.dataset.filter === activeFilter));
    }
  };

  const syncUrl = () => {
    const url = new URL(window.location.href);
    const query = searchInput.value.trim();
    if (query) {
      url.searchParams.set("q", query);
    } else {
      url.searchParams.delete("q");
    }
    if (activeFilter !== "all") {
      url.searchParams.set("filter", activeFilter);
    } else {
      url.searchParams.delete("filter");
    }
    const next = `${url.pathname}${url.search}${url.hash}`;
    const current = `${window.location.pathname}${window.location.search}${window.location.hash}`;
    if (next !== current) {
      window.history.replaceState(null, "", next);
    }
  };

  const updateProjects = (shouldSyncUrl = true) => {
    const terms = searchInput.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const isFiltering = terms.length > 0 || activeFilter !== "all";
    let visibleCount = 0;

    for (const card of projectCards) {
      const searchText = card.dataset.search || "";
      const matchesQuery = terms.every((term) => searchText.includes(term));
      const matches = matchesQuery && matchesFilter(card, activeFilter);
      card.hidden = !matches;
      if (matches) visibleCount += 1;
    }

    if (!isFiltering) {
      projectCount.textContent = `${totalCount} ${totalCount === 1 ? "project" : "projects"}`;
    } else {
      projectCount.textContent = `Showing ${visibleCount} of ${totalCount} ${totalCount === 1 ? "project" : "projects"}`;
    }
    noResults.hidden = visibleCount > 0;

    // Hide featured and ecosystem sections while filtering so only matches show.
    for (const id of ["featured", "ecosystems"]) {
      const section = document.getElementById(id);
      if (section) section.hidden = isFiltering;
    }

    if (shouldSyncUrl) syncUrl();
  };

  // Restore initial state from URL query parameters (?q=...&filter=...).
  const params = new URLSearchParams(window.location.search);
  const initialQuery = params.get("q");
  const initialFilter = params.get("filter");
  if (initialQuery) searchInput.value = initialQuery;
  if (initialFilter) setActiveChip(initialFilter);
  if (initialQuery || initialFilter) updateProjects(false);

  searchInput.addEventListener("input", () => updateProjects(true));

  for (const chip of filterChips) {
    chip.addEventListener("click", () => {
      setActiveChip(chip.dataset.filter || "all");
      updateProjects(true);
    });
  }

  document.addEventListener("keydown", (event) => {
    if (event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey) {
      const target = event.target;
      const isEditable =
        target instanceof HTMLInputElement ||
        target instanceof HTMLTextAreaElement ||
        target instanceof HTMLSelectElement ||
        (target instanceof HTMLElement && target.isContentEditable);
      if (!isEditable) {
        event.preventDefault();
        searchInput.focus();
        searchInput.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    } else if (event.key === "Escape" && document.activeElement === searchInput) {
      if (searchInput.value || activeFilter !== "all") {
        searchInput.value = "";
        setActiveChip("all");
        updateProjects(true);
      }
    }
  });
}

// --- One-click copy buttons for code/command blocks ---
const copyText = async (text) => {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }
  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.setAttribute("readonly", "");
  textarea.style.position = "fixed";
  textarea.style.left = "-9999px";
  document.body.appendChild(textarea);
  textarea.select();
  const ok = document.execCommand("copy");
  textarea.remove();
  if (!ok) throw new Error("Copy failed");
};

for (const block of document.querySelectorAll("pre.command-block")) {
  const code = block.querySelector("code");
  if (!code || !block.parentNode) continue;

  const wrapper = document.createElement("div");
  wrapper.className = "command-block-wrap";
  block.parentNode.insertBefore(wrapper, block);
  wrapper.appendChild(block);

  const button = document.createElement("button");
  button.type = "button";
  button.className = "copy-button";
  button.textContent = "Copy";
  button.setAttribute("aria-label", "Copy code to clipboard");

  let resetTimer = 0;
  button.addEventListener("click", async () => {
    window.clearTimeout(resetTimer);
    try {
      await copyText(code.textContent || "");
      button.textContent = "Copied";
      button.dataset.state = "copied";
    } catch {
      button.textContent = "Failed";
      button.dataset.state = "failed";
    }
    resetTimer = window.setTimeout(() => {
      button.textContent = "Copy";
      delete button.dataset.state;
    }, 1800);
  });

  wrapper.appendChild(button);
}
