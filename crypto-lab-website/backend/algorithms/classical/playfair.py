"""Playfair Cipher implementation with 5x5 key matrix and digraph tracing."""

import re
from typing import Dict, Any, List, Tuple


def _build_matrix(key: str) -> Tuple[List[List[str]], Dict[str, Tuple[int, int]]]:
    """Build the 5x5 Playfair matrix merging I and J."""
    cleaned_key = re.sub(r"[^A-Za-z]", "", key or "MONARCHY").upper().replace("J", "I")
    if not cleaned_key:
        cleaned_key = "MONARCHY"

    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # J omitted
    seen = set()
    sequence: List[str] = []

    for ch in cleaned_key + alphabet:
        if ch not in seen:
            seen.add(ch)
            sequence.append(ch)

    matrix = [sequence[r * 5 : (r + 1) * 5] for r in range(5)]
    positions = {matrix[r][c]: (r, c) for r in range(5) for c in range(5)}
    return matrix, positions


def _prepare_digraphs(text: str, mode: str) -> List[Tuple[str, str]]:
    """Clean text and split into Playfair digraph pairs."""
    cleaned = re.sub(r"[^A-Za-z]", "", text).upper().replace("J", "I")
    if not cleaned:
        raise ValueError("Playfair Cipher requires at least one English alphabet letter (A-Z).")

    if mode == "decrypt":
        if len(cleaned) % 2 != 0:
            cleaned += "X"
        return [(cleaned[i], cleaned[i + 1]) for i in range(0, len(cleaned), 2)]

    pairs: List[Tuple[str, str]] = []
    i = 0
    while i < len(cleaned):
        a = cleaned[i]
        if i + 1 < len(cleaned):
            b = cleaned[i + 1]
            if a == b:
                filler = "Q" if a == "X" else "X"
                pairs.append((a, filler))
                i += 1
            else:
                pairs.append((a, b))
                i += 2
        else:
            filler = "Q" if a == "X" else "X"
            pairs.append((a, filler))
            i += 1
    return pairs


def process_playfair(text: str, mode: str = "encrypt", params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Encrypt or decrypt using the Playfair 5x5 digraph substitution cipher."""
    params = params or {}
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    key = str(params.get("key", "MONARCHY")).strip()
    if not key:
        raise ValueError("Keyword cannot be empty.")

    matrix, pos = _build_matrix(key)
    pairs = _prepare_digraphs(text, mode)
    shift = 1 if mode == "encrypt" else -1

    result_pairs: List[str] = []
    steps: List[Dict[str, Any]] = []

    for idx, (a, b) in enumerate(pairs):
        ra, ca = pos[a]
        rb, cb = pos[b]

        if ra == rb:
            rule = "same_row"
            na = matrix[ra][(ca + shift) % 5]
            nb = matrix[rb][(cb + shift) % 5]
        elif ca == cb:
            rule = "same_col"
            na = matrix[(ra + shift) % 5][ca]
            nb = matrix[(rb + shift) % 5][cb]
        else:
            rule = "rectangle"
            na = matrix[ra][cb]
            nb = matrix[rb][ca]

        out_pair = f"{na}{nb}"
        result_pairs.append(out_pair)

        steps.append({
            "pair_index": idx + 1,
            "input_pair": f"{a}{b}",
            "output_pair": out_pair,
            "rule": rule,
            "coords_in": [[ra, ca], [rb, cb]],
            "coords_out": [list(pos[na]), list(pos[nb])],
        })

    result = "".join(result_pairs)
    out_bytes = result.encode("utf-8")

    return {
        "result": result,
        "hex": out_bytes.hex(),
        "output_bytes": out_bytes,
        "steps": steps,
        "extra": {
            "matrix": matrix,
            "cleaned_key": re.sub(r"[^A-Za-z]", "", key).upper().replace("J", "I") or "MONARCHY",
            "pairs_input": [f"{a}{b}" for a, b in pairs],
            "pairs_output": result_pairs,
            "spaced_result": " ".join(result_pairs),
        },
    }
