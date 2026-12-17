"use strict";

const searchInput = document.querySelector("#project-search");
const projectCards = Array.from(document.querySelectorAll("#project-grid .project-card"));
const projectCount = document.querySelector("#project-count");
const noResults = document.querySelector("#no-results");

if (searchInput && projectCount && noResults) {
  const totalCount = projectCards.length;

  const updateProjects = () => {
    const terms = searchInput.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let visibleCount = 0;

    for (const card of projectCards) {
      const searchText = card.dataset.search || "";
      const matches = terms.every((term) => searchText.includes(term));
      card.hidden = !matches;
      if (matches) visibleCount += 1;
    }

    if (terms.length === 0) {
      projectCount.textContent = `${totalCount} ${totalCount === 1 ? "project" : "projects"}`;
    } else {
      projectCount.textContent = `Showing ${visibleCount} of ${totalCount} ${totalCount === 1 ? "project" : "projects"}`;
    }
    noResults.hidden = visibleCount > 0;

    // Hide the featured and suite sections while filtering so only matches show.
    for (const id of ["featured", "ecosystems"]) {
      const section = document.getElementById(id);
      if (section) section.hidden = terms.length > 0;
    }
  };

  searchInput.addEventListener("input", updateProjects);
}
