"""Hill Cipher implementation (2x2 and 3x3) with determinant mod 26 & inverse matrix."""

import re
from typing import Dict, Any, List
from utils.math_helpers import matrix_mod_inverse


def _parse_key_matrix(key_input: Any, size: int) -> List[List[int]]:
    """Parse key either from integer list/string or alphabetic keyword."""
    if isinstance(key_input, list):
        nums = [int(x) % 26 for x in key_input]
    else:
        raw = str(key_input or "").strip()
        if not raw:
            raise ValueError("Hill Cipher key cannot be empty.")
        # Check if numeric tokens
        tokens = [t for t in re.split(r"[\s,;]+", raw) if t]
        if all(re.fullmatch(r"-?\d+", t) for t in tokens):
            nums = [int(t) % 26 for t in tokens]
        else:
            letters = re.sub(r"[^A-Za-z]", "", raw).upper()
            if not letters:
                raise ValueError("Invalid key format. Provide numbers (e.g. '3 3 2 5') or letters (e.g. 'HILL').")
            nums = [ord(ch) - ord("A") for ch in letters]

    expected = size * size
    if len(nums) != expected:
        raise ValueError(
            f"A {size}x{size} Hill matrix requires exactly {expected} values, got {len(nums)}."
        )

    return [nums[r * size : (r + 1) * size] for r in range(size)]


def _multiply_matrix_vector(matrix: List[List[int]], vec: List[int]) -> List[int]:
    """Multiply square matrix by column vector modulo 26."""
    size = len(matrix)
    return [
        sum(matrix[r][c] * vec[c] for c in range(size)) % 26
        for r in range(size)
    ]


def process_hill(text: str, mode: str = "encrypt", params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Encrypt or decrypt text using the Hill Cipher (mod 26)."""
    params = params or {}
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    try:
        size = int(params.get("size", 2))
    except (TypeError, ValueError):
        raise ValueError("Matrix size must be 2 or 3.")
    if size not in (2, 3):
        raise ValueError("Hill Cipher supports 2x2 or 3x3 matrices.")

    default_key = "3 3 2 5" if size == 2 else "6 24 1 13 16 10 20 17 15"
    key_input = params.get("key", default_key)
    key_matrix = _parse_key_matrix(key_input, size)

    # Validate invertibility mod 26 (needed for decryption and valid Hill keys)
    inv_info = matrix_mod_inverse(key_matrix, 26)
    active_matrix = key_matrix if mode == "encrypt" else inv_info["inverse"]

    cleaned = re.sub(r"[^A-Za-z]", "", text).upper()
    if not cleaned:
        raise ValueError("Hill Cipher requires at least one English alphabet letter (A-Z).")

    pad_count = (size - (len(cleaned) % size)) % size
    padded_text = cleaned + ("X" * pad_count)

    output_blocks: List[str] = []
    steps: List[Dict[str, Any]] = []

    for i in range(0, len(padded_text), size):
        block = padded_text[i : i + size]
        vec_in = [ord(ch) - ord("A") for ch in block]
        vec_out = _multiply_matrix_vector(active_matrix, vec_in)
        block_out = "".join(chr(v + ord("A")) for v in vec_out)
        output_blocks.append(block_out)

        steps.append({
            "block_index": (i // size) + 1,
            "input_block": block,
            "output_block": block_out,
            "input_vector": vec_in,
            "output_vector": vec_out,
        })

    result = "".join(output_blocks)
    out_bytes = result.encode("utf-8")

    return {
        "result": result,
        "hex": out_bytes.hex(),
        "output_bytes": out_bytes,
        "steps": steps,
        "extra": {
            "matrix_size": size,
            "key_matrix": key_matrix,
            "inverse_matrix": inv_info["inverse"],
            "adjugate_matrix": inv_info["adjugate"],
            "determinant": inv_info["determinant"],
            "determinant_mod_26": inv_info["determinant_mod"],
            "determinant_inverse_mod_26": inv_info["determinant_inverse"],
            "active_matrix": active_matrix,
            "padded_input": padded_text,
            "padding_added": pad_count,
        },
    }
