/**
 * Saves baselineCiphertext on first run and updates both Shannon Diffusion (Avalanche)
 * and Plaintext-Ciphertext Correlation bars dynamically.
 */
(function (window) {
  let baselineCiphertext = null;
  let lastMetrics = null;

  function updateBaselineBadge() {
    const badge = document.getElementById("baselineBadge");
    if (!badge) return;

    if (baselineCiphertext !== null) {
      badge.classList.add("active");
      badge.textContent = window.I18n.t("metrics.using_baseline", "Baseline Ciphertext Active");
    } else {
      badge.classList.remove("active");
      badge.textContent = window.I18n.t("metrics.no_baseline", "Baseline: Waiting for 1st Run");
    }
  }

  function levelFromPercent(pct) {
    if (pct < 20.0) return "low";
    if (pct < 40.0) return "medium";
    return "high";
  }

  function render(metrics) {
    if (!metrics) return;
    lastMetrics = metrics;

    const cr = metrics.change_rate || {};
    const rel = metrics.relationship || {};

    // 1. Diffusion / Avalanche Bar
    const bitPct = Math.min(100, Math.max(0, Number(cr.bit_diff_percent || 0)));
    const level = cr.level || levelFromPercent(bitPct);

    const crBar = document.getElementById("changeRateBar");
    const crVal = document.getElementById("changeRateVal");
    const crTag = document.getElementById("changeRateTag");
    const crFrac = document.getElementById("changeRateFraction");
    const crChar = document.getElementById("changeRateChar");

    if (crBar) {
      crBar.style.width = `${bitPct}%`;
      crBar.className = `progress-fill avalanche ${level}`;
    }
    if (crVal) crVal.textContent = `${bitPct.toFixed(2)}%`;
    if (crTag) {
      crTag.textContent = window.I18n.t(`metrics.status.${cr.status}`, cr.status || "—");
      crTag.className = `metric-tag ${level}`;
    }
    if (crFrac) {
      const changed = cr.bits_changed ?? 0;
      const total = cr.total_bits ?? 0;
      const unitLabel = window.I18n.t("metrics.bits_changed", "bits changed");
      crFrac.textContent = `${changed} / ${total} ${unitLabel}`;
    }
    if (crChar) {
      const charPct = Number(cr.char_diff_percent ?? 0).toFixed(2);
      crChar.textContent = `${window.I18n.t("metrics.char_diff", "Char diff")}: ${charPct}%`;
    }

    // 2. Plaintext-Ciphertext Statistical Correlation & Confusion Bar
    const corrPct = Math.min(100, Math.max(0, Number(rel.correlation_percent || 0)));
    const corrLevel = corrPct <= 20 ? "high" : corrPct <= 50 ? "medium" : "low";

    const relBar = document.getElementById("relationBar");
    const relVal = document.getElementById("relationVal");
    const relTag = document.getElementById("relationTag");
    const relCorrText = document.getElementById("relationCorrText");
    const relEntropyText = document.getElementById("relationEntropyText");

    if (relBar) relBar.style.width = `${corrPct}%`;
    if (relVal) relVal.textContent = `${corrPct.toFixed(2)}%`;
    if (relTag) {
      relTag.textContent = window.I18n.t(`metrics.status.${rel.status}`, rel.status || "—");
      relTag.className = `metric-tag ${corrLevel}`;
    }
    if (relCorrText) {
      const corrLabel = window.I18n.t("metrics.stat_corr", "Statistical Correlation");
      const confLabel = window.I18n.t(`metrics.status.${rel.status}`, rel.status || "");
      relCorrText.textContent = `${corrPct.toFixed(2)}% ${corrLabel} — ${confLabel}`;
    }
    if (relEntropyText) {
      relEntropyText.textContent = `Entropy: ${Number(rel.entropy_bits ?? 0).toFixed(3)} / 8 bits (r=${rel.pearson_r ?? 0})`;
    }

    updateBaselineBadge();
  }

  function reset() {
    baselineCiphertext = null;
    lastMetrics = null;
    const crBar = document.getElementById("changeRateBar");
    const relBar = document.getElementById("relationBar");
    if (crBar) {
      crBar.style.width = "0%";
      crBar.className = "progress-fill avalanche low";
    }
    if (relBar) relBar.style.width = "0%";
    const crVal = document.getElementById("changeRateVal");
    const relVal = document.getElementById("relationVal");
    if (crVal) crVal.textContent = "0.00%";
    if (relVal) relVal.textContent = "0.00%";
    ["changeRateTag", "relationTag"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.textContent = "—";
        el.className = "metric-tag";
      }
    });
    const crFrac = document.getElementById("changeRateFraction");
    if (crFrac) crFrac.textContent = "0 / 0 bits changed";
    const crChar = document.getElementById("changeRateChar");
    if (crChar) crChar.textContent = "Char diff: 0.00%";
    const relCorr = document.getElementById("relationCorrText");
    if (relCorr) relCorr.textContent = "0.00% Statistical Correlation";
    const relEnt = document.getElementById("relationEntropyText");
    if (relEnt) relEnt.textContent = "Entropy: 0.000 / 8 bits";
    updateBaselineBadge();
  }

  function init() {
    window.addEventListener("languageChanged", () => {
      updateBaselineBadge();
      if (lastMetrics) render(lastMetrics);
    });
    updateBaselineBadge();
  }

  window.MetricsBar = {
    init,
    render,
    reset,
    ensureBaseline: (outputText) => {
      if (baselineCiphertext === null && outputText) {
        baselineCiphertext = outputText;
        updateBaselineBadge();
      }
    },
    getBaseline: () => baselineCiphertext,
    clearBaseline: () => {
      baselineCiphertext = null;
      updateBaselineBadge();
    },
  };
})(window);
