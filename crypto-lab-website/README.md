# Crypto Lab Website 🔐

Interactive educational cryptography workbench built with **Flask** (Python) and **Vanilla JS / CSS** with full **Arabic (RTL) & English (LTR)** bilingual support, dark cyber-lab theme, step-by-step mathematical visualizers, and live **Avalanche / Statistical Relationship** metrics.

## Implemented Algorithms (7)

1. **Classical**
   - **Caesar Cipher**: Shift encryption/decryption with per-character modular arithmetic trace.
   - **Playfair Cipher**: 5×5 key matrix (`I/J` merged), digraph preparation, and row/column/rectangle rules.
   - **Hill Cipher**: 2×2 & 3×3 matrix encryption/decryption with determinant mod 26, adjugate, and inverse matrix $K^{-1} \bmod 26$.
2. **Symmetric**
   - **DES**: 64-bit block encryption/decryption (ECB & CBC), Hex/Base64 output, and 16-round Feistel state breakdown.
   - **AES**: AES-128 / AES-192 / AES-256 (ECB & CBC), simultaneous Hex & Base64 outputs, and 4×4 state matrix inspection.
3. **Asymmetric**
   - **RSA**: Prime generation ($p, q$), modulus $n$, Euler totient $\varphi(n)$, public/private exponents $(e, d)$, and modular exponentiation steps.
4. **Hashing**
   - **SHA-256 & MD5**: One-way digest generation, Merkle-Damgård 512-bit block padding breakdown, binary preview, and digest verification.

## Quick Start

```bash
cd F:\crypto-lab-website\backend
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Project Structure

- `backend/app.py`: Flask REST API + static frontend server
- `backend/algorithms/`: Modular algorithm implementations (`classical`, `symmetric`, `asymmetric`, `hashing`)
- `backend/utils/`: Modular math helpers (`math_helpers.py`) & Avalanche/statistical metrics (`crypto_metrics.py`)
- `frontend/`: Dark-themed responsive UI (`index.html`, `algorithm.html`, `css/`, `js/`, `locales/`)
