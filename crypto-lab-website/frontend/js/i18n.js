/**
 * Internationalization (AR / EN) with automatic RTL / LTR switching.
 */
(function (window) {
  const STORAGE_KEY = "crypto_lab_lang";
  let currentLang = localStorage.getItem(STORAGE_KEY) || "en";
  let translations = {};

  function getNestedValue(obj, path) {
    return path.split(".").reduce((acc, part) => (acc && acc[part] !== undefined ? acc[part] : null), obj);
  }

  function t(key, fallback = "") {
    const val = getNestedValue(translations, key);
    return val !== null ? val : fallback || key;
  }

  function applyDirection(lang) {
    const html = document.documentElement;
    html.lang = lang;
    html.dir = lang === "ar" ? "rtl" : "ltr";

    const langLabel = document.getElementById("langLabel");
    if (langLabel) {
      langLabel.textContent = lang === "ar" ? "English" : "العربية";
    }
  }

  function applyDomTranslations() {
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      const text = t(key);
      if (text && text !== key) {
        el.textContent = text;
      }
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      const text = t(key);
      if (text && text !== key) {
        el.setAttribute("placeholder", text);
      }
    });
  }

  async function loadLanguage(lang) {
    currentLang = lang === "ar" ? "ar" : "en";
    localStorage.setItem(STORAGE_KEY, currentLang);
    applyDirection(currentLang);

    try {
      const res = await fetch(`locales/${currentLang}.json`, { cache: "no-cache" });
      if (res.ok) {
        translations = await res.json();
      }
    } catch (err) {
      console.error("Failed to load locale:", err);
    }

    applyDomTranslations();
    window.dispatchEvent(new CustomEvent("languageChanged", { detail: { lang: currentLang } }));
  }

  function init() {
    const toggleBtn = document.getElementById("langToggle");
    if (toggleBtn) {
      toggleBtn.addEventListener("click", () => {
        loadLanguage(currentLang === "en" ? "ar" : "en");
      });
    }
    return loadLanguage(currentLang);
  }

  window.I18n = {
    init,
    loadLanguage,
    t,
    getLang: () => currentLang,
    applyDomTranslations,
  };
})(window);
