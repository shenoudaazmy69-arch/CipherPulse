/**
 * Home page controller: fetches algorithms and renders 4 organized category groups.
 */
(function (window) {
  let allAlgorithms = [];
  let activeCategory = "all";
  let searchQuery = "";

  const GROUP_ORDER = [
    { key: "classical", accent: "primary" },
    { key: "symmetric", accent: "purple" },
    { key: "asymmetric", accent: "primary" },
    { key: "hashing", accent: "purple" },
  ];

  function renderCard(algo, lang, accent) {
    const name = algo.name[lang] || algo.name.en;
    const summary = algo.summary[lang] || algo.summary.en;
    const keySpec = algo.key_spec[lang] || algo.key_spec.en;
    const categoryLabel = window.I18n.t(`categories.${algo.category}`, algo.category);
    const openText = window.I18n.t("home.open_tool", "Open Lab");
    const extraClass = accent === "purple" ? "accent-purple" : "";

    return `
      <a class="algo-card ${extraClass}" href="algorithm.html?algo=${encodeURIComponent(algo.id)}">
        <div>
          <div class="algo-card-top">
            <span class="algo-category-tag">${categoryLabel}</span>
            <span class="algo-badge">${algo.badge}</span>
          </div>
          <h3>${name}</h3>
          <p>${summary}</p>
        </div>
        <div class="algo-card-footer">
          <span class="key-spec">🔑 ${keySpec}</span>
          <span class="launch-btn">${openText} →</span>
        </div>
      </a>
    `;
  }

  function renderGroups() {
    const container = document.getElementById("algoGroups");
    if (!container) return;

    const lang = window.I18n.getLang();
    const filtered = allAlgorithms.filter((algo) => {
      const matchesCat = activeCategory === "all" || algo.category === activeCategory;
      if (!matchesCat) return false;
      if (!searchQuery) return true;
      const haystack = `${algo.name.en} ${algo.name.ar} ${algo.summary.en} ${algo.summary.ar} ${algo.badge}`.toLowerCase();
      return haystack.includes(searchQuery.toLowerCase());
    });

    if (filtered.length === 0) {
      container.innerHTML = `<div class="panel" style="text-align:center;color:var(--text-muted)">${window.I18n.t("home.no_results", "No algorithms found.")}</div>`;
      return;
    }

    const html = GROUP_ORDER.map((grp) => {
      const items = filtered.filter((a) => a.category === grp.key);
      if (!items.length) return "";
      const groupTitle = window.I18n.t(`categories.${grp.key}`, grp.key);
      const cardsHtml = items.map((algo) => renderCard(algo, lang, grp.accent)).join("");

      return `
        <div class="group-section" data-group="${grp.key}">
          <div class="group-header">
            <h2 class="group-title">
              <span class="group-dot"></span>
              <span>${groupTitle}</span>
            </h2>
            <span class="group-count">${items.length}</span>
          </div>
          <div class="algo-grid">${cardsHtml}</div>
        </div>
      `;
    }).join("");

    container.innerHTML = html;
  }

  function bindFilters() {
    const pills = document.getElementById("categoryPills");
    if (pills) {
      pills.addEventListener("click", (e) => {
        const btn = e.target.closest(".pill-btn");
        if (!btn) return;
        pills.querySelectorAll(".pill-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        activeCategory = btn.dataset.category || "all";
        renderGroups();
      });
    }

    const searchInput = document.getElementById("algoSearch");
    if (searchInput) {
      searchInput.addEventListener("input", (e) => {
        searchQuery = e.target.value.trim();
        renderGroups();
      });
    }
  }

  async function init() {
    await window.I18n.init();
    bindFilters();

    try {
      const data = await window.CryptoAPI.fetchAlgorithms();
      allAlgorithms = data.algorithms || [];
      renderGroups();
    } catch (err) {
      const container = document.getElementById("algoGroups");
      if (container) {
        container.innerHTML = `<div class="alert-error">Backend connection error: ${err.message}</div>`;
      }
    }

    window.addEventListener("languageChanged", renderGroups);
  }

  document.addEventListener("DOMContentLoaded", init);
})(window);
