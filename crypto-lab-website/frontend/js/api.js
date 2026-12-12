/**
 * API client for communicating with the Flask Crypto Lab Backend (http://127.0.0.1:5000).
 */
(function (window) {
  function resolveApiBase() {
    if (window.location.protocol.startsWith("http") && (window.location.port === "5000" || (window.location.hostname !== "127.0.0.1" && window.location.hostname !== "localhost"))) {
      return "/api";
    }
    return window.location.port === "5000" ? "/api" : "http://127.0.0.1:5000/api";
  }

  const API_BASE = resolveApiBase();

  async function requestJson(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const res = await fetch(url, {
      headers: {
        "Content-Type": "application/json",
        ...(options.headers || {}),
      },
      ...options,
    });

    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.success === false) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  window.CryptoAPI = {
    fetchAlgorithms: () => requestJson("/algorithms"),
    fetchAlgorithmMeta: (algoId) => requestJson(`/algorithms/${encodeURIComponent(algoId)}`),
    processCrypto: (payload) =>
      requestJson("/process", {
        method: "POST",
        body: JSON.stringify(payload),
      }),
    generateRsaKeys: (payload) =>
      requestJson("/rsa/generate", {
        method: "POST",
        body: JSON.stringify(payload),
      }),
    validateHillMatrix: (payload) =>
      requestJson("/hill/validate", {
        method: "POST",
        body: JSON.stringify(payload),
      }),
    previewPlayfairMatrix: (key) =>
      requestJson("/playfair/matrix", {
        method: "POST",
        body: JSON.stringify({ key }),
      }),
  };
})(window);
