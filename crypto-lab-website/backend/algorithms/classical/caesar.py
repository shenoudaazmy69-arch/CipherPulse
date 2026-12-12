"""Caesar Cipher implementation with character-by-character shift steps."""

from typing import Dict, Any, List


def process_caesar(text: str, mode: str = "encrypt", params: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Encrypt or decrypt text using the Caesar Cipher.
    Preserves case and non-ASCII/non-alphabetic characters while recording shift steps.
    """
    params = params or {}
    if text is None or text == "":
        raise ValueError("Input text cannot be empty.")

    try:
        raw_shift = int(params.get("shift", 3))
    except (TypeError, ValueError):
        raise ValueError("Shift key must be an integer.")

    effective_shift = raw_shift % 26
    direction = 1 if mode == "encrypt" else -1
    applied_shift = (effective_shift * direction) % 26

    output_chars: List[str] = []
    steps: List[Dict[str, Any]] = []

    for idx, ch in enumerate(text):
        if "A" <= ch <= "Z" or "a" <= ch <= "z":
            base = ord("A") if ch.isupper() else ord("a")
            original_pos = ord(ch) - base
            new_pos = (original_pos + applied_shift) % 26
            new_ch = chr(base + new_pos)
            output_chars.append(new_ch)

            if len(steps) < 60:
                op_sign = "+" if mode == "encrypt" else "-"
                steps.append({
                    "index": idx,
                    "input_char": ch,
                    "output_char": new_ch,
                    "original_pos": original_pos,
                    "new_pos": new_pos,
                    "shift": effective_shift,
                    "formula": f"({original_pos} {op_sign} {effective_shift}) mod 26 = {new_pos}",
                    "is_alpha": True,
                })
        else:
            output_chars.append(ch)
            if len(steps) < 60:
                steps.append({
                    "index": idx,
                    "input_char": ch,
                    "output_char": ch,
                    "original_pos": None,
                    "new_pos": None,
                    "shift": effective_shift,
                    "formula": "Non-alphabetic (unchanged)",
                    "is_alpha": False,
                })

    result = "".join(output_chars)
    out_bytes = result.encode("utf-8")

    return {
        "result": result,
        "hex": out_bytes.hex(),
        "output_bytes": out_bytes,
        "steps": steps,
        "extra": {
            "raw_shift": raw_shift,
            "effective_shift": effective_shift,
            "applied_shift": applied_shift,
            "total_chars": len(text),
            "steps_truncated": len(text) > 60,
        },
    }
