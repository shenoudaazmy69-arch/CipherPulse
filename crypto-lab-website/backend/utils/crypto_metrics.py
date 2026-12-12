"""Cryptographic metrics: Binary Hamming distance (Avalanche) & Plaintext-Ciphertext Correlation."""

import base64
import binascii
import math
from collections import Counter
from typing import Optional, Dict, Any


def _to_bytes(text: str) -> bytes:
    """Convert text string to UTF-8 bytes safely."""
    return (text or "").encode("utf-8", errors="replace")


def _smart_decode_output(text: str, algo_id: str = "") -> bytes:
    """
    Decode Hex or Base64 output to raw binary bytes for true bit-level Avalanche
    measurement when applicable (DES, AES, Hashing), otherwise use UTF-8 bytes.
    """
    cleaned = (text or "").strip()
    if not cleaned:
        return b""

    algo = (algo_id or "").lower()
    if algo in ("des", "aes", "hash"):
        compact = cleaned.replace(" ", "")
        if len(compact) >= 16 and len(compact) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in compact):
            try:
                return bytes.fromhex(compact)
            except ValueError:
                pass
        if len(compact) >= 8 and len(compact) % 4 == 0:
            try:
                return base64.b64decode(compact, validate=True)
            except (binascii.Error, ValueError):
                pass

    return _to_bytes(cleaned)


def _shannon_entropy(data: bytes) -> float:
    """Compute Shannon entropy in bits per byte (0.0 to 8.0)."""
    if not data:
        return 0.0
    length = len(data)
    counts = Counter(data)
    entropy = 0.0
    for count in counts.values():
        p = count / length
        entropy -= p * math.log2(p)
    return entropy


def _pearson_correlation(x_bytes: bytes, y_bytes: bytes) -> float:
    """Compute Pearson correlation coefficient between two byte sequences."""
    n = min(len(x_bytes), len(y_bytes))
    if n < 2:
        return 0.0

    xs = [float(b) for b in x_bytes[:n]]
    ys = [float(b) for b in y_bytes[:n]]

    mean_x = sum(xs) / n
    mean_y = sum(ys) / n

    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mean_x) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - mean_y) ** 2 for y in ys))

    if den_x == 0.0 or den_y == 0.0:
        return 0.0
    return max(-1.0, min(1.0, num / (den_x * den_y)))


def _index_of_coincidence(text: str) -> float:
    """Compute Index of Coincidence over ASCII letters or bytes."""
    letters = [c.upper() for c in text if c.isalpha() and ord(c) < 128]
    n = len(letters)
    if n < 2:
        data = _to_bytes(text)
        bn = len(data)
        if bn < 2:
            return 0.0
        counts = Counter(data)
        return sum(c * (c - 1) for c in counts.values()) / (bn * (bn - 1))

    counts = Counter(letters)
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def _bit_diff(a: bytes, b: bytes) -> Dict[str, Any]:
    """Compute bit-level Hamming distance across two byte sequences."""
    max_len = max(len(a), len(b))
    if max_len == 0:
        return {"bits_changed": 0, "total_bits": 0, "bit_diff_percent": 0.0}

    a_padded = a.ljust(max_len, b"\x00")
    b_padded = b.ljust(max_len, b"\x00")

    bits_changed = 0
    for ba, bb in zip(a_padded, b_padded):
        bits_changed += (ba ^ bb).bit_count()

    total_bits = max_len * 8
    percent = (bits_changed / total_bits) * 100.0 if total_bits else 0.0
    return {
        "bits_changed": bits_changed,
        "total_bits": total_bits,
        "bit_diff_percent": round(percent, 2),
    }


def _char_diff_percent(a: str, b: str) -> float:
    """Compute positional character change percentage between two strings."""
    max_len = max(len(a), len(b))
    if max_len == 0:
        return 0.0
    a_pad = a.ljust(max_len, "\0")
    b_pad = b.ljust(max_len, "\0")
    changed = sum(1 for ca, cb in zip(a_pad, b_pad) if ca != cb)
    return round((changed / max_len) * 100.0, 2)


def calculate_crypto_metrics(
    plaintext: str,
    output_text: str,
    baseline_output: Optional[str] = None,
    output_bytes: Optional[bytes] = None,
    algorithm: str = "",
) -> Dict[str, Any]:
    """
    Calculate binary Hamming-distance Avalanche Effect (vs baseline or plaintext)
    and Plaintext-Ciphertext statistical correlation & confusion metrics.
    """
    in_bytes = _to_bytes(plaintext)
    out_bytes = output_bytes if output_bytes is not None else _smart_decode_output(output_text, algorithm)

    if baseline_output is not None and baseline_output != "":
        compared_against = "baseline"
        base_bytes = _smart_decode_output(baseline_output, algorithm)
        target_bytes = out_bytes if output_bytes is not None else _smart_decode_output(output_text, algorithm)
        bit_stats = _bit_diff(base_bytes, target_bytes)
        char_percent = _char_diff_percent(baseline_output, output_text)
    else:
        compared_against = "plaintext"
        bit_stats = _bit_diff(in_bytes, out_bytes)
        char_percent = _char_diff_percent(plaintext, output_text)

    # Statistical Correlation & Confusion
    pearson_r = _pearson_correlation(in_bytes, out_bytes)
    correlation_percent = round(abs(pearson_r) * 100.0, 2)
    independence_percent = round(100.0 - correlation_percent, 2)

    entropy_bits = _shannon_entropy(out_bytes)
    entropy_percent = round((entropy_bits / 8.0) * 100.0, 2) if out_bytes else 0.0
    ioc = round(_index_of_coincidence(output_text), 4)

    bit_pct = bit_stats["bit_diff_percent"]
    if bit_pct == 0:
        avalanche_level = "low"
        avalanche_status = "identical"
    elif bit_pct < 20.0:
        avalanche_level = "low"
        avalanche_status = "low_diffusion"
    elif bit_pct < 40.0:
        avalanche_level = "medium"
        avalanche_status = "moderate_diffusion"
    else:
        avalanche_level = "high"
        avalanche_status = "ideal_avalanche" if 40.0 <= bit_pct <= 60.0 else "strong_transformation"

    if correlation_percent <= 20.0:
        relation_status = "high_confusion"
    elif correlation_percent <= 50.0:
        relation_status = "moderate_confusion"
    else:
        relation_status = "low_confusion"

    return {
        "change_rate": {
            "compared_against": compared_against,
            "bit_diff_percent": bit_stats["bit_diff_percent"],
            "char_diff_percent": char_percent,
            "bits_changed": bit_stats["bits_changed"],
            "total_bits": bit_stats["total_bits"],
            "level": avalanche_level,
            "status": avalanche_status,
        },
        "relationship": {
            "pearson_r": round(pearson_r, 4),
            "correlation_percent": correlation_percent,
            "independence_percent": independence_percent,
            "entropy_bits": round(entropy_bits, 3),
            "entropy_percent": entropy_percent,
            "index_of_coincidence": ioc,
            "input_length": len(plaintext),
            "output_length": len(output_text),
            "status": relation_status,
        },
    }
