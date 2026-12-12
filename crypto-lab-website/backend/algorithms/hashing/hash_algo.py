"""Cryptographic Hashing implementation (SHA-256 and MD5) with Merkle-Damgard block info."""

import base64
import hashlib
from typing import Dict, Any


SUPPORTED_HASHES = {
    "SHA-256": {"fn": hashlib.sha256, "digest_bits": 256, "block_bits": 512},
    "MD5": {"fn": hashlib.md5, "digest_bits": 128, "block_bits": 512},
}


def process_hash(text: str, mode: str = "hash", params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Compute SHA-256 or MD5 digest and inspect block padding & binary output."""
    params = params or {}
    if text is None or text == "":
        raise ValueError("Input text cannot be empty.")

    variant = str(params.get("variant", "SHA-256")).upper().replace("SHA256", "SHA-256")
    if variant not in SUPPORTED_HASHES:
        raise ValueError(f"Unsupported hash algorithm '{variant}'. Choose SHA-256 or MD5.")

    if mode == "decrypt":
        raise ValueError("Cryptographic hash functions are one-way and cannot be decrypted.")

    spec = SUPPORTED_HASHES[variant]
    raw_bytes = text.encode("utf-8")
    digest_obj = spec["fn"](raw_bytes)
    digest_bytes = digest_obj.digest()
    hex_digest = digest_obj.hexdigest()
    b64_digest = base64.b64encode(digest_bytes).decode("ascii")
    binary_preview = " ".join(f"{b:08b}" for b in digest_bytes[:8]) + " ..."

    # Merkle-Damgard 512-bit block padding calculation
    msg_bit_len = len(raw_bytes) * 8
    total_with_one_and_len = msg_bit_len + 1 + 64
    num_blocks = (total_with_one_and_len + 511) // 512
    padded_bits = num_blocks * 512
    zero_pad_bits = padded_bits - msg_bit_len - 1 - 64

    output_format = str(params.get("output_format", "hex")).lower()
    result = b64_digest if output_format == "base64" else hex_digest

    # Optional integrity verification check
    compare_hash = str(params.get("compare_hash", "")).strip()
    verified = None
    if compare_hash:
        verified = compare_hash.lower() == hex_digest.lower() or compare_hash == b64_digest

    steps = [
        {
            "stage": "input_encoding",
            "label": "UTF-8 Byte Encoding",
            "value": f"{len(raw_bytes)} bytes ({msg_bit_len} bits)",
            "preview": raw_bytes[:24].hex().upper(),
        },
        {
            "stage": "merkle_damgard_padding",
            "label": "512-bit Block Padding (1 + 0s + 64-bit length)",
            "value": f"{num_blocks} block(s) × 512 bits = {padded_bits} bits (0-padding: {zero_pad_bits} bits)",
            "preview": f"Original: {msg_bit_len} bits -> Padded: {padded_bits} bits",
        },
        {
            "stage": "compression",
            "label": f"{variant} Compression Function",
            "value": f"Produces fixed {spec['digest_bits']}-bit ({len(digest_bytes)}-byte) digest",
            "preview": hex_digest,
        },
    ]

    return {
        "result": result,
        "hex": hex_digest,
        "base64": b64_digest,
        "output_bytes": digest_bytes,
        "steps": steps,
        "extra": {
            "variant": variant,
            "digest_bits": spec["digest_bits"],
            "digest_bytes": len(digest_bytes),
            "input_bits": msg_bit_len,
            "padded_bits": padded_bits,
            "blocks_count": num_blocks,
            "binary_preview": binary_preview,
            "verified": verified,
        },
    }
