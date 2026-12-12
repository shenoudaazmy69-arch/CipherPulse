/**
 * Algorithm Workbench Controller for algorithm.html.
 * Supports dynamic inputs for all 7 algorithms, Playfair 5x5 live preview,
 * Hill 2x2/3x3 matrix grid + invertibility check, RSA random key generation,
 * Sample Data demo button, Reset Baseline, and real-time Avalanche updates.
 */
(function (window) {
  let algoId = "caesar";
  let algoMeta = null;
  let currentMode = "encrypt";
  let lastResponse = null;
  let debounceTimer = null;

  function showToast(msg) {
    const toast = document.getElementById("toast");
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 2200);
  }

  function showError(msg) {
    const box = document.getElementById("errorBox");
    if (!box) return;
    if (!msg) {
      box.classList.add("hidden");
      box.textContent = "";
    } else {
      box.textContent = msg;
      box.classList.remove("hidden");
    }
  }

  function randomHex(byteCount) {
    const arr = new Uint8Array(byteCount);
    window.crypto.getRandomValues(arr);
    return Array.from(arr, (b) => b.toString(16).padStart(2, "0")).join("").toUpperCase();
  }

  function renderHeader() {
    if (!algoMeta) return;
    const lang = window.I18n.getLang();
    const displayName = algoMeta.name[lang] || algoMeta.name.en;
    document.getElementById("algoTitle").textContent = displayName;
    document.getElementById("navAlgoName").textContent = displayName;
    document.getElementById("algoSummary").textContent = algoMeta.summary[lang] || algoMeta.summary.en;
    document.getElementById("algoBadge").textContent = algoMeta.badge;
    document.title = `${algoMeta.name.en} — Cyber-Crypto Lab`;
  }

  function setupModeSwitch() {
    const encBtn = document.getElementById("btnModeEncrypt");
    const decBtn = document.getElementById("btnModeDecrypt");
    if (!encBtn || !decBtn) return;

    if (algoId === "hash") {
      currentMode = "hash";
      encBtn.dataset.mode = "hash";
      encBtn.setAttribute("data-i18n", "modes.hash");
      encBtn.textContent = window.I18n.t("modes.hash", "Hash");
      decBtn.classList.add("hidden");
    } else {
      currentMode = "encrypt";
      encBtn.dataset.mode = "encrypt";
      encBtn.setAttribute("data-i18n", "modes.encrypt");
      encBtn.textContent = window.I18n.t("modes.encrypt", "Encrypt");
      decBtn.classList.remove("hidden");
    }

    document.querySelectorAll(".mode-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.mode === currentMode);
      btn.addEventListener("click", () => {
        currentMode = btn.dataset.mode;
        document.querySelectorAll(".mode-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        if (currentMode !== "decrypt") {
          hideDecryptTimeBadge();
        }
      });
    });
  }

  function renderMatrixTable(matrix, title) {
    const rows = matrix
      .map((row) => `<tr>${row.map((cell) => `<td>${cell}</td>`).join("")}</tr>`)
      .join("");
    return `
      <div class="matrix-card">
        ${title ? `<div class="matrix-title">${title}</div>` : ""}
        <table class="matrix-table">${rows}</table>
      </div>`;
  }

  async function updatePlayfairPreview() {
    const previewEl = document.getElementById("playfairPreview");
    const keyInput = document.getElementById("paramKey");
    if (!previewEl || !keyInput) return;
    try {
      const data = await window.CryptoAPI.previewPlayfairMatrix(keyInput.value || "MONARCHY");
      previewEl.innerHTML = renderMatrixTable(data.matrix, window.I18n.t("visuals.playfair_matrix", "5×5 Matrix Preview"));
    } catch (_) {
      // Ignore transient preview errors
    }
  }

  function renderHillMatrixGrid(size, values) {
    const gridWrap = document.getElementById("hillGridWrap");
    if (!gridWrap) return;
    const defaults2 = [3, 3, 2, 5];
    const defaults3 = [6, 24, 1, 13, 16, 10, 20, 17, 15];
    const nums = Array.isArray(values) && values.length === size * size
      ? values
      : (size === 2 ? defaults2 : defaults3);

    gridWrap.innerHTML = `
      <div class="hill-grid size-${size}" id="hillGrid">
        ${nums.map((v, i) => `<input type="number" class="form-control hill-cell" data-cell="${i}" value="${v}" />`).join("")}
      </div>`;
  }

  function getHillGridValues() {
    const cells = Array.from(document.querySelectorAll("#hillGrid .hill-cell"));
    return cells.map((c) => Number(c.value || 0));
  }

  async function checkHillValidity() {
    const statusEl = document.getElementById("hillValidationBox");
    if (!statusEl) return;
    const size = Number(document.getElementById("paramSize")?.value ?? 2);
    const key = getHillGridValues();

    try {
      const res = await window.CryptoAPI.validateHillMatrix({ size, key });
      statusEl.classList.remove("hidden", "valid", "invalid");
      if (res.valid) {
        statusEl.classList.add("valid");
        statusEl.textContent = `✓ Invertible mod 26 | det = ${res.determinant} (mod 26 = ${res.determinant_mod}), det⁻¹ = ${res.determinant_inverse}`;
      } else {
        statusEl.classList.add("invalid");
        statusEl.textContent = `✗ ${res.error}`;
      }
    } catch (err) {
      statusEl.classList.remove("hidden", "valid");
      statusEl.classList.add("invalid");
      statusEl.textContent = `✗ ${err.message}`;
    }
  }

  function renderDynamicParams() {
    const container = document.getElementById("dynamicParams");
    if (!container) return;
    const t = window.I18n.t;

    if (algoId === "caesar") {
      container.innerHTML = `
        <div class="form-group" style="margin-bottom:0;">
          <label class="form-label" for="paramShift">${t("params.shift", "Shift (0–25)")}</label>
          <input type="number" id="paramShift" class="form-control code-ltr" min="0" max="25" value="3" />
        </div>`;
    } else if (algoId === "playfair") {
      container.innerHTML = `
        <div class="form-group">
          <label class="form-label" for="paramKey">${t("params.keyword", "Keyword")}</label>
          <input type="text" id="paramKey" class="form-control code-ltr" value="MONARCHY" />
        </div>
        <div id="playfairPreview"></div>`;
      document.getElementById("paramKey").addEventListener("input", updatePlayfairPreview);
      updatePlayfairPreview();
    } else if (algoId === "hill") {
      container.innerHTML = `
        <div class="params-grid" style="margin-bottom:0.75rem;">
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="paramSize">${t("params.matrix_size", "Matrix Size")}</label>
            <select id="paramSize" class="form-control">
              <option value="2" selected>2 × 2</option>
              <option value="3">3 × 3</option>
            </select>
          </div>
          <div class="form-group" style="display:flex;align-items:flex-end;margin-bottom:0;">
            <button type="button" id="checkHillBtn" class="btn-secondary btn-purple" style="width:100%">
              ✓ ${t("params.check_hill", "Check Invertibility (mod 26)")}
            </button>
          </div>
        </div>
        <div class="form-group" style="margin-bottom:0;">
          <label class="form-label">${t("params.hill_key", "Key Matrix Grid")}</label>
          <div id="hillGridWrap"></div>
          <div id="hillValidationBox" class="hill-validation hidden"></div>
        </div>`;
      renderHillMatrixGrid(2);
      document.getElementById("paramSize").addEventListener("change", (e) => {
        renderHillMatrixGrid(Number(e.target.value));
        document.getElementById("hillValidationBox").classList.add("hidden");
      });
      document.getElementById("checkHillBtn").addEventListener("click", checkHillValidity);
    } else if (algoId === "des") {
      container.innerHTML = `
        <div class="form-group">
          <label class="form-label" for="paramKey">
            <span>${t("params.des_key", "8-Byte Key (or 16 Hex)")}</span>
            <button type="button" id="genKeyBtn" class="btn-secondary btn-sm">${t("params.generate_key", "Random Key")}</button>
          </label>
          <input type="text" id="paramKey" class="form-control code-ltr" value="133457799BBCDFF1" />
        </div>
        <div class="params-grid">
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="paramMode">${t("params.cipher_mode", "Mode")}</label>
            <select id="paramMode" class="form-control">
              <option value="ECB" selected>ECB</option>
              <option value="CBC">CBC</option>
            </select>
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="paramFormat">${t("params.output_format", "Display Format")}</label>
            <select id="paramFormat" class="form-control">
              <option value="hex" selected>Hex</option>
              <option value="base64">Base64</option>
            </select>
          </div>
        </div>
        <div class="form-group hidden" id="ivGroup" style="margin-top:0.8rem;margin-bottom:0;">
          <label class="form-label" for="paramIv">${t("params.iv", "IV (16 Hex or 8 Bytes)")}</label>
          <input type="text" id="paramIv" class="form-control code-ltr" value="0123456789ABCDEF" />
        </div>`;
      document.getElementById("paramMode").addEventListener("change", (e) => {
        document.getElementById("ivGroup").classList.toggle("hidden", e.target.value !== "CBC");
      });
      document.getElementById("genKeyBtn").addEventListener("click", () => {
        document.getElementById("paramKey").value = randomHex(8);
      });
    } else if (algoId === "aes") {
      container.innerHTML = `
        <div class="params-grid" style="margin-bottom:0.8rem;">
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="paramKeySize">${t("params.aes_key_size", "Key Size")}</label>
            <select id="paramKeySize" class="form-control">
              <option value="128" selected>AES-128 (16B)</option>
              <option value="192">AES-192 (24B)</option>
              <option value="256">AES-256 (32B)</option>
            </select>
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="paramMode">${t("params.cipher_mode", "Mode")}</label>
            <select id="paramMode" class="form-control">
              <option value="CBC" selected>CBC</option>
              <option value="ECB">ECB</option>
            </select>
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="paramFormat">${t("params.output_format", "Display Format")}</label>
            <select id="paramFormat" class="form-control">
              <option value="hex" selected>Hex</option>
              <option value="base64">Base64</option>
            </select>
          </div>
        </div>
        <div class="form-group">
          <label class="form-label" for="paramKey">
            <span>${t("params.aes_key", "Key (Text or Hex)")}</span>
            <button type="button" id="genKeyBtn" class="btn-secondary btn-sm">${t("params.generate_key", "Random Key")}</button>
          </label>
          <input type="text" id="paramKey" class="form-control code-ltr" value="MySecretAESKey16" />
        </div>
        <div class="form-group" id="ivGroup" style="margin-bottom:0;">
          <label class="form-label" for="paramIv">${t("params.iv", "IV (32 Hex or 16 Bytes)")}</label>
          <input type="text" id="paramIv" class="form-control code-ltr" value="000102030405060708090A0B0C0D0E0F" />
        </div>`;
      document.getElementById("paramMode").addEventListener("change", (e) => {
        document.getElementById("ivGroup").classList.toggle("hidden", e.target.value !== "CBC");
      });
      document.getElementById("genKeyBtn").addEventListener("click", () => {
        const bits = Number(document.getElementById("paramKeySize").value || 128);
        document.getElementById("paramKey").value = randomHex(bits / 8);
      });
    } else if (algoId === "rsa") {
      container.innerHTML = `
        <div class="params-grid" style="margin-bottom:0.75rem;">
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="rsaBits">${t("params.rsa_bits", "Prime Bit Size")}</label>
            <select id="rsaBits" class="form-control">
              <option value="8">8-bit</option>
              <option value="12">12-bit</option>
              <option value="16" selected>16-bit</option>
              <option value="24">24-bit</option>
            </select>
          </div>
          <div class="form-group" style="display:flex;align-items:flex-end;margin-bottom:0;">
            <button type="button" id="rsaGenBtn" class="btn-secondary btn-purple" style="width:100%">${t("params.rsa_gen", "Generate Random Keys")}</button>
          </div>
        </div>
        <div class="params-grid">
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="rsaP">${t("params.rsa_p", "Prime p")}</label>
            <input type="number" id="rsaP" class="form-control code-ltr" value="61" />
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="rsaQ">${t("params.rsa_q", "Prime q")}</label>
            <input type="number" id="rsaQ" class="form-control code-ltr" value="53" />
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="rsaE">${t("params.rsa_e", "Public e")}</label>
            <input type="number" id="rsaE" class="form-control code-ltr" value="17" />
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="rsaN">${t("params.rsa_n", "Modulus n")}</label>
            <input type="number" id="rsaN" class="form-control code-ltr" value="3233" />
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="rsaPhi">${t("params.rsa_phi", "Totient φ(n)")}</label>
            <input type="number" id="rsaPhi" class="form-control code-ltr" value="3120" readonly />
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="rsaD">${t("params.rsa_d", "Private d")}</label>
            <input type="number" id="rsaD" class="form-control code-ltr" value="2753" />
          </div>
        </div>`;

      document.getElementById("rsaGenBtn").addEventListener("click", async () => {
        showError("");
        try {
          const bits = Number(document.getElementById("rsaBits").value || 16);
          const keys = await window.CryptoAPI.generateRsaKeys({ bits });
          document.getElementById("rsaP").value = keys.p;
          document.getElementById("rsaQ").value = keys.q;
          document.getElementById("rsaN").value = keys.n;
          document.getElementById("rsaPhi").value = keys.phi_n;
          document.getElementById("rsaE").value = keys.e;
          document.getElementById("rsaD").value = keys.d;
          showToast(`RSA keys generated: n=${keys.n}`);
        } catch (err) {
          showError(err.message);
        }
      });
    } else if (algoId === "hash") {
      container.innerHTML = `
        <div class="params-grid">
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="paramVariant">${t("params.hash_variant", "Hash Type")}</label>
            <select id="paramVariant" class="form-control">
              <option value="SHA-256" selected>SHA-256</option>
              <option value="MD5">MD5</option>
            </select>
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label" for="paramFormat">${t("params.output_format", "Output Format")}</label>
            <select id="paramFormat" class="form-control">
              <option value="hex" selected>Hex</option>
              <option value="base64">Base64</option>
            </select>
          </div>
        </div>
        <div class="form-group" style="margin-top:0.8rem;margin-bottom:0;">
          <label class="form-label" for="paramCompare">${t("params.compare_hash", "Verify Against Digest (optional)")}</label>
          <input type="text" id="paramCompare" class="form-control code-ltr" placeholder="Paste expected hex/base64 hash..." />
        </div>`;
    }
  }

  function collectParams() {
    if (algoId === "caesar") {
      return { shift: Number(document.getElementById("paramShift")?.value ?? 3) };
    }
    if (algoId === "playfair") {
      return { key: document.getElementById("paramKey")?.value ?? "MONARCHY" };
    }
    if (algoId === "hill") {
      return {
        size: Number(document.getElementById("paramSize")?.value ?? 2),
        key: getHillGridValues(),
      };
    }
    if (algoId === "des") {
      return {
        key: document.getElementById("paramKey")?.value ?? "",
        cipher_mode: document.getElementById("paramMode")?.value ?? "ECB",
        output_format: document.getElementById("paramFormat")?.value ?? "hex",
        iv: document.getElementById("paramIv")?.value ?? "",
      };
    }
    if (algoId === "aes") {
      return {
        key_size: Number(document.getElementById("paramKeySize")?.value ?? 128),
        key: document.getElementById("paramKey")?.value ?? "",
        cipher_mode: document.getElementById("paramMode")?.value ?? "CBC",
        output_format: document.getElementById("paramFormat")?.value ?? "hex",
        iv: document.getElementById("paramIv")?.value ?? "",
      };
    }
    if (algoId === "rsa") {
      return {
        p: document.getElementById("rsaP")?.value,
        q: document.getElementById("rsaQ")?.value,
        n: document.getElementById("rsaN")?.value,
        phi_n: document.getElementById("rsaPhi")?.value,
        e: document.getElementById("rsaE")?.value,
        d: document.getElementById("rsaD")?.value,
      };
    }
    if (algoId === "hash") {
      return {
        variant: document.getElementById("paramVariant")?.value ?? "SHA-256",
        output_format: document.getElementById("paramFormat")?.value ?? "hex",
        compare_hash: document.getElementById("paramCompare")?.value ?? "",
      };
    }
    return {};
  }

  function applyPreset(example) {
    if (!example) return;
    document.getElementById("inputText").value = example.text || "";

    if (example.mode && algoId !== "hash") {
      currentMode = example.mode;
      document.querySelectorAll(".mode-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.mode === currentMode);
      });
    }

    const p = example.params || {};
    if (algoId === "caesar" && p.shift !== undefined) {
      document.getElementById("paramShift").value = p.shift;
    } else if (algoId === "playfair" && p.key !== undefined) {
      document.getElementById("paramKey").value = p.key;
      updatePlayfairPreview();
    } else if (algoId === "hill") {
      const size = Number(p.size || 2);
      document.getElementById("paramSize").value = size;
      let vals = p.key;
      if (typeof vals === "string") {
        vals = vals.trim().split(/[\s,;]+/).map(Number);
      }
      renderHillMatrixGrid(size, vals);
    } else if (algoId === "des") {
      if (p.key) document.getElementById("paramKey").value = p.key;
      if (p.cipher_mode) {
        document.getElementById("paramMode").value = p.cipher_mode;
        document.getElementById("ivGroup").classList.toggle("hidden", p.cipher_mode !== "CBC");
      }
      if (p.iv) document.getElementById("paramIv").value = p.iv;
      if (p.output_format) document.getElementById("paramFormat").value = p.output_format;
    } else if (algoId === "aes") {
      if (p.key_size) document.getElementById("paramKeySize").value = p.key_size;
      if (p.key) document.getElementById("paramKey").value = p.key;
      if (p.cipher_mode) {
        document.getElementById("paramMode").value = p.cipher_mode;
        document.getElementById("ivGroup").classList.toggle("hidden", p.cipher_mode !== "CBC");
      }
      if (p.iv) document.getElementById("paramIv").value = p.iv;
      if (p.output_format) document.getElementById("paramFormat").value = p.output_format;
    } else if (algoId === "rsa") {
      if (p.p) document.getElementById("rsaP").value = p.p;
      if (p.q) document.getElementById("rsaQ").value = p.q;
      if (p.n) document.getElementById("rsaN").value = p.n;
      if (p.phi_n) document.getElementById("rsaPhi").value = p.phi_n;
      if (p.e) document.getElementById("rsaE").value = p.e;
      if (p.d) document.getElementById("rsaD").value = p.d;
    } else if (algoId === "hash") {
      if (p.variant) document.getElementById("paramVariant").value = p.variant;
      if (p.output_format) document.getElementById("paramFormat").value = p.output_format;
    }
  }

  function renderVisualsAndSteps(data) {
    const extrasEl = document.getElementById("visualExtras");
    const stepsEl = document.getElementById("stepsContainer");
    const countEl = document.getElementById("stepsCount");
    const t = window.I18n.t;

    const extra = data.extra || {};
    const steps = data.steps || [];
    countEl.textContent = steps.length;

    let extrasHtml = "";
    if (algoId === "playfair" && extra.matrix) {
      extrasHtml += renderMatrixTable(extra.matrix, t("visuals.playfair_matrix", "5×5 Key Matrix"));
    } else if (algoId === "hill" && extra.key_matrix) {
      extrasHtml += renderMatrixTable(extra.key_matrix, t("visuals.hill_key_matrix", "Key Matrix (K)"));
      if (extra.inverse_matrix) {
        extrasHtml += renderMatrixTable(extra.inverse_matrix, t("visuals.hill_inv_matrix", "Inverse Matrix (K⁻¹ mod 26)"));
      }
      extrasHtml += `
        <div class="matrix-card" style="flex:1;min-width:190px;">
          <div class="matrix-title">${t("visuals.hill_math", "Modular Arithmetic")}</div>
          <div class="step-card-body">
            det(K) = ${extra.determinant}<br/>
            det(K) mod 26 = ${extra.determinant_mod_26}<br/>
            det⁻¹ mod 26 = ${extra.determinant_inverse_mod_26}<br/>
            Padded: ${extra.padded_input}
          </div>
        </div>`;
    } else if (algoId === "des" && extra.feistel_rounds) {
      const roundRows = extra.feistel_rounds
        .slice(0, 16)
        .map(
          (r) =>
            `<div class="step-card"><div class="step-card-head">R${r.round}<span>K:${r.subkey_hex.slice(0, 6)}</span></div><div class="step-card-body">L:${r.left_hex}<br/>R:${r.right_hex}</div></div>`
        )
        .join("");
      extrasHtml += `<div style="width:100%"><div class="matrix-title">${t("visuals.des_rounds", "16 Feistel Rounds (Block 1)")}</div><div class="steps-grid">${roundRows}</div></div>`;
    } else if (algoId === "aes" && steps.length && steps[0].state_in) {
      extrasHtml += renderMatrixTable(steps[0].state_in, `${t("visuals.aes_states", "State")} (In)`);
      extrasHtml += renderMatrixTable(steps[0].state_out, `${t("visuals.aes_states", "State")} (Out)`);
      extrasHtml += `
        <div class="matrix-card">
          <div class="matrix-title">${extra.variant} (${extra.cipher_mode})</div>
          <div class="step-card-body">Rounds: ${extra.rounds}<br/>Block: 128-bit<br/>Blocks: ${extra.total_blocks}</div>
        </div>`;
    } else if (algoId === "rsa") {
      extrasHtml += `
        <div class="rsa-math-grid">
          <div class="rsa-stat"><small>n</small><strong>${extra.n}</strong></div>
          ${extra.e !== undefined ? `<div class="rsa-stat"><small>e (Public)</small><strong>${extra.e}</strong></div>` : ""}
          ${extra.d !== undefined ? `<div class="rsa-stat"><small>d (Private)</small><strong>${extra.d}</strong></div>` : ""}
          <div class="rsa-stat"><small>Blocks</small><strong>${extra.block_count}</strong></div>
        </div>`;
    } else if (algoId === "hash" && extra.binary_preview) {
      extrasHtml += `
        <div class="matrix-card" style="width:100%;">
          <div class="matrix-title">${extra.variant} (${extra.digest_bits}-bit Digest)</div>
          <div class="step-card-body">Binary preview: ${extra.binary_preview}</div>
        </div>`;
    }

    extrasEl.innerHTML = extrasHtml;

    if (!steps.length) {
      stepsEl.innerHTML = `<div class="step-card">${t("workbench.no_steps", "No steps.")}</div>`;
      return;
    }

    stepsEl.innerHTML = steps
      .map((s) => {
        if (algoId === "caesar") {
          return `<div class="step-card"><div class="step-card-head">#${s.index + 1}<span>'${s.input_char}' → '${s.output_char}'</span></div><div class="step-card-body">${s.formula}</div></div>`;
        }
        if (algoId === "playfair") {
          return `<div class="step-card"><div class="step-card-head">Pair ${s.pair_index}<span>${s.input_pair} → ${s.output_pair}</span></div><div class="step-card-body">Rule: ${s.rule}</div></div>`;
        }
        if (algoId === "hill") {
          return `<div class="step-card"><div class="step-card-head">Block ${s.block_index}<span>${s.input_block} → ${s.output_block}</span></div><div class="step-card-body">[${s.input_vector.join(",")}] → [${s.output_vector.join(",")}]</div></div>`;
        }
        if (algoId === "des" || algoId === "aes") {
          return `<div class="step-card"><div class="step-card-head">Block ${s.block_index}<span>${algoId === "des" ? "64-bit" : "128-bit"}</span></div><div class="step-card-body">In: ${s.input_block_hex}<br/>Out: ${s.output_block_hex}</div></div>`;
        }
        if (algoId === "rsa") {
          return `<div class="step-card"><div class="step-card-head">#${s.index}<span>'${s.char}'</span></div><div class="step-card-body">${s.formula}</div></div>`;
        }
        if (algoId === "hash") {
          return `<div class="step-card"><div class="step-card-head">${s.label}</div><div class="step-card-body">${s.value}<br/>${s.preview}</div></div>`;
        }
        return "";
      })
      .join("");
  }

  function hideDecryptTimeBadge() {
    const badge = document.getElementById("decrypt-time-badge");
    const valEl = document.getElementById("decrypt-time-value");
    if (badge) badge.classList.add("hidden");
    if (valEl) valEl.textContent = "0.00 ms";
  }

  function showDecryptTimeBadge(ms) {
    const badge = document.getElementById("decrypt-time-badge");
    const valEl = document.getElementById("decrypt-time-value");
    if (!badge || !valEl || ms === null || ms === undefined) return;
    const num = Number(ms);
    const formatted = num > 0 && num < 0.01 ? num.toFixed(3) : num.toFixed(2);
    valEl.textContent = `${formatted} ms`;
    badge.classList.remove("hidden");
  }

  async function executeAlgorithm({ setBaselineIfEmpty = true } = {}) {
    showError("");
    const verifyBox = document.getElementById("verifyBox");
    if (verifyBox) verifyBox.classList.add("hidden");

    const text = document.getElementById("inputText").value;
    if (!text) return;

    const runBtn = document.getElementById("runBtn");
    const originalLabel = runBtn.textContent;
    runBtn.disabled = true;
    runBtn.textContent = window.I18n.t("workbench.running", "Processing...");

    try {
      const payload = {
        algorithm: algoId,
        mode: currentMode,
        text,
        params: collectParams(),
        baseline_output: window.MetricsBar.getBaseline(),
      };

      const data = await window.CryptoAPI.processCrypto(payload);
      lastResponse = data;

      document.getElementById("outputBox").textContent = data.result || "—";

      if (currentMode === "decrypt" && data.decrypt_time_ms !== null && data.decrypt_time_ms !== undefined) {
        showDecryptTimeBadge(data.decrypt_time_ms);
      } else {
        hideDecryptTimeBadge();
      }

      const altFormats = document.getElementById("altFormats");
      const hexRow = document.getElementById("hexRow");
      const b64Row = document.getElementById("b64Row");

      if (data.hex || data.base64) {
        altFormats.classList.remove("hidden");
        if (data.hex) {
          hexRow.classList.remove("hidden");
          document.getElementById("hexVal").textContent = data.hex;
        } else {
          hexRow.classList.add("hidden");
        }
        if (data.base64) {
          b64Row.classList.remove("hidden");
          document.getElementById("b64Val").textContent = data.base64;
        } else {
          b64Row.classList.add("hidden");
        }
      } else {
        altFormats.classList.add("hidden");
      }

      if (algoId === "hash" && data.extra && data.extra.verified !== null) {
        if (data.extra.verified) {
          verifyBox.textContent = window.I18n.t("workbench.verify_match", "Hash matches!");
          verifyBox.classList.remove("hidden");
        } else {
          showError(window.I18n.t("workbench.verify_mismatch", "Hash does not match."));
        }
      }

      // Auto-save first ciphertext/hash as baselineCiphertext for instant Avalanche testing
      if (setBaselineIfEmpty && (currentMode === "encrypt" || currentMode === "hash")) {
        window.MetricsBar.ensureBaseline(data.result || "");
      }
      window.MetricsBar.render(data.metrics);
      renderVisualsAndSteps(data);
    } catch (err) {
      hideDecryptTimeBadge();
      showError(err.message);
    } finally {
      runBtn.disabled = false;
      runBtn.textContent = window.I18n.t("workbench.run", originalLabel);
    }
  }

  function bindWorkbenchEvents() {
    document.getElementById("runBtn").addEventListener("click", () => executeAlgorithm());

    // Live Avalanche recalculation whenever Plaintext changes
    document.getElementById("inputText").addEventListener("input", () => {
      if (currentMode === "decrypt") return;
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => {
        if (document.getElementById("inputText").value.trim()) {
          executeAlgorithm({ setBaselineIfEmpty: false });
        }
      }, 200);
    });

    document.getElementById("sampleBtn").addEventListener("click", () => {
      if (!algoMeta || !algoMeta.examples || !algoMeta.examples.length) return;
      window.MetricsBar.clearBaseline();
      applyPreset(algoMeta.examples[0]);
      executeAlgorithm({ setBaselineIfEmpty: true });
    });

    document.getElementById("resetBaselineBtn").addEventListener("click", () => {
      window.MetricsBar.clearBaseline();
      showToast(window.I18n.t("metrics.baseline_cleared", "Baseline reset. Next run saves new baseline."));
      if (document.getElementById("inputText").value.trim()) {
        executeAlgorithm({ setBaselineIfEmpty: true });
      }
    });

    document.getElementById("swapBtn").addEventListener("click", () => {
      const output = document.getElementById("outputBox").textContent;
      if (!output || output === "—") return;
      document.getElementById("inputText").value = output;
      if (algoId !== "hash") {
        currentMode = currentMode === "encrypt" ? "decrypt" : "encrypt";
        document.querySelectorAll(".mode-btn").forEach((b) => {
          b.classList.toggle("active", b.dataset.mode === currentMode);
        });
        if (currentMode !== "decrypt") {
          hideDecryptTimeBadge();
        }
      }
    });

    document.getElementById("copyBtn").addEventListener("click", async () => {
      const text = document.getElementById("outputBox").textContent;
      if (!text || text === "—") return;
      await navigator.clipboard.writeText(text);
      showToast(window.I18n.t("workbench.copied", "Copied!"));
    });

    document.querySelectorAll(".copy-alt").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const target = document.getElementById(btn.dataset.target);
        if (!target || !target.textContent) return;
        await navigator.clipboard.writeText(target.textContent);
        showToast(window.I18n.t("workbench.copied", "Copied!"));
      });
    });
  }

  async function init() {
    const params = new URLSearchParams(window.location.search);
    algoId = (params.get("algo") || "caesar").toLowerCase();

    await window.I18n.init();
    window.MetricsBar.init();

    try {
      const res = await window.CryptoAPI.fetchAlgorithmMeta(algoId);
      algoMeta = res.algorithm;
      renderHeader();
      setupModeSwitch();
      renderDynamicParams();
      bindWorkbenchEvents();

      if (algoMeta.examples && algoMeta.examples.length > 0) {
        applyPreset(algoMeta.examples[0]);
        executeAlgorithm({ setBaselineIfEmpty: true });
      }
    } catch (err) {
      showError(`Could not load algorithm '${algoId}': ${err.message}`);
    }

    window.addEventListener("languageChanged", () => {
      renderHeader();
      const savedInput = document.getElementById("inputText")?.value;
      const savedParams = collectParams();
      renderDynamicParams();
      applyPreset({ text: savedInput, mode: currentMode, params: savedParams });
      if (lastResponse) renderVisualsAndSteps(lastResponse);
    });
  }

  document.addEventListener("DOMContentLoaded", init);
})(window);
