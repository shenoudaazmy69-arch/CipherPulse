"""Flask application entry point for Crypto Lab API & static frontend serving."""

import os
import sys
import time
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from algorithms import run_algorithm
from algorithms.asymmetric.rsa import generate_rsa_parameters
from algorithms.classical.hill import _parse_key_matrix
from algorithms.classical.playfair import _build_matrix
from algorithms_meta import get_all_algorithms, get_algorithm_by_id
from utils.crypto_metrics import calculate_crypto_metrics
from utils.math_helpers import matrix_mod_inverse


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
    CORS(app)

    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "algorithms_count": len(get_all_algorithms()),
        })

    @app.get("/api/algorithms")
    def list_algorithms():
        return jsonify({
            "success": True,
            "algorithms": get_all_algorithms(),
        })

    @app.get("/api/algorithms/<algo_id>")
    def get_algorithm(algo_id: str):
        meta = get_algorithm_by_id(algo_id)
        if not meta:
            return jsonify({"success": False, "error": f"Algorithm '{algo_id}' not found."}), 404
        return jsonify({"success": True, "algorithm": meta})

    def _handle_rsa_generate():
        payload = request.get_json(silent=True) or {}
        try:
            bits = int(payload.get("bits", 16))
            p = payload.get("p")
            q = payload.get("q")
            e = payload.get("e")
            p_int = int(p) if p not in (None, "") else None
            q_int = int(q) if q not in (None, "") else None
            e_int = int(e) if e not in (None, "") else None

            if (p_int is None) != (q_int is None):
                raise ValueError("Provide both primes p and q, or leave both blank for automatic generation.")

            keys = generate_rsa_parameters(bits=bits, p=p_int, q=q_int, e=e_int)
            return jsonify({"success": True, **keys})
        except ValueError as exc:
            return jsonify({"success": False, "error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"success": False, "error": f"Key generation error: {exc}"}), 500

    @app.post("/api/rsa/generate")
    def rsa_generate():
        return _handle_rsa_generate()

    @app.post("/api/rsa/keygen")
    def rsa_keygen():
        return _handle_rsa_generate()

    @app.post("/api/hill/validate")
    def hill_validate():
        payload = request.get_json(silent=True) or {}
        try:
            size = int(payload.get("size", 2))
            key_input = payload.get("key", "")
            matrix = _parse_key_matrix(key_input, size)
            inv_info = matrix_mod_inverse(matrix, 26)
            return jsonify({
                "success": True,
                "valid": True,
                "matrix": matrix,
                **inv_info,
            })
        except ValueError as exc:
            return jsonify({"success": True, "valid": False, "error": str(exc)}), 200

    @app.post("/api/playfair/matrix")
    def playfair_matrix_preview():
        payload = request.get_json(silent=True) or {}
        key = str(payload.get("key", "MONARCHY"))
        matrix, _ = _build_matrix(key)
        return jsonify({"success": True, "matrix": matrix})

    @app.post("/api/process")
    def process_crypto():
        payload = request.get_json(silent=True) or {}
        algo_id = str(payload.get("algorithm", "")).strip().lower()
        mode = str(payload.get("mode", "encrypt")).strip().lower()
        text = payload.get("text", "")
        params = payload.get("params") or {}
        baseline_output = payload.get("baseline_output")

        if not algo_id:
            return jsonify({"success": False, "error": "Field 'algorithm' is required."}), 400

        if mode not in ("encrypt", "decrypt", "hash"):
            return jsonify({"success": False, "error": "Invalid mode. Use 'encrypt', 'decrypt', or 'hash'."}), 400

        try:
            start_time = time.perf_counter()
            output_data = run_algorithm(algo_id=algo_id, text=text, mode=mode, params=params)
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 3)

            output_bytes = output_data.pop("output_bytes", None)
            result_text = output_data.get("result", "")

            metrics = calculate_crypto_metrics(
                plaintext=text,
                output_text=result_text,
                baseline_output=baseline_output,
                output_bytes=output_bytes,
                algorithm=algo_id,
            )

            return jsonify({
                "success": True,
                "algorithm": algo_id,
                "mode": mode,
                "result": result_text,
                "decrypt_time_ms": elapsed_ms if mode == "decrypt" else None,
                "hex": output_data.get("hex"),
                "base64": output_data.get("base64"),
                "steps": output_data.get("steps", []),
                "extra": output_data.get("extra", {}),
                "metrics": metrics,
            })
        except ValueError as exc:
            return jsonify({"success": False, "error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"success": False, "error": f"Processing failed: {exc}"}), 500

    @app.post("/api/metrics")
    def compute_metrics_only():
        payload = request.get_json(silent=True) or {}
        plaintext = payload.get("plaintext", "")
        output_text = payload.get("output_text", "")
        baseline_output = payload.get("baseline_output")
        algorithm = payload.get("algorithm", "")
        metrics = calculate_crypto_metrics(
            plaintext=plaintext,
            output_text=output_text,
            baseline_output=baseline_output,
            algorithm=algorithm,
        )
        return jsonify({"success": True, "metrics": metrics})

    @app.get("/")
    def serve_index():
        return send_from_directory(str(FRONTEND_DIR), "index.html")

    @app.get("/<path:filename>")
    def serve_frontend_files(filename: str):
        file_path = FRONTEND_DIR / filename
        if file_path.is_file():
            return send_from_directory(str(FRONTEND_DIR), filename)
        return jsonify({"success": False, "error": "Resource not found."}), 404

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="127.0.0.1", port=port, debug=debug)
