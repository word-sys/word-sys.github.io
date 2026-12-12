"use strict";

const searchInput = document.querySelector("#project-search");
const projectCards = Array.from(document.querySelectorAll(".project-card"));
const projectCount = document.querySelector("#project-count");
const noResults = document.querySelector("#no-results");

if (searchInput && projectCount && noResults) {
  const updateProjects = () => {
    const query = searchInput.value.trim().toLowerCase();
    let visibleCount = 0;

    for (const card of projectCards) {
      const matches = card.dataset.search.includes(query);
      card.hidden = !matches;
      if (matches) visibleCount += 1;
    }

    projectCount.textContent = `${visibleCount} ${visibleCount === 1 ? "project" : "projects"}`;
    noResults.hidden = visibleCount > 0;
  };

  searchInput.addEventListener("input", updateProjects);
}
