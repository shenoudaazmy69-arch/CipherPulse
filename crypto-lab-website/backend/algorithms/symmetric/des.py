"""DES Cipher implementation using PyCryptodome + educational 64-bit block/round preview."""

import base64
import binascii
from typing import Dict, Any, List
from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad


def _parse_des_key(key_raw: str) -> bytes:
    """Parse an 8-byte DES key from either 16 hex chars or UTF-8 string."""
    key_str = (key_raw or "").strip()
    if not key_str:
        raise ValueError("DES key cannot be empty (requires 8 characters or 16 hex digits).")

    # If exact 16 hex characters, interpret as raw 8-byte hex key
    if len(key_str) == 16 and all(c in "0123456789abcdefABCDEF" for c in key_str):
        return bytes.fromhex(key_str)

    key_bytes = key_str.encode("utf-8")
    if len(key_bytes) != 8:
        raise ValueError(
            f"DES requires an exact 8-byte (64-bit) key or 16 hex chars. Current length: {len(key_bytes)} bytes."
        )
    return key_bytes


def _parse_iv(iv_raw: str) -> bytes:
    """Parse an 8-byte IV from 16 hex chars or 8-byte UTF-8 string."""
    iv_str = (iv_raw or "").strip()
    if not iv_str:
        return b"\x00" * 8
    if len(iv_str) == 16 and all(c in "0123456789abcdefABCDEF" for c in iv_str):
        return bytes.fromhex(iv_str)
    iv_bytes = iv_str.encode("utf-8")
    if len(iv_bytes) != 8:
        raise ValueError(
            f"DES CBC IV must be exactly 8 bytes or 16 hex chars. Current length: {len(iv_bytes)} bytes."
        )
    return iv_bytes


def _decode_ciphertext(text: str, input_format: str) -> bytes:
    """Decode ciphertext from Hex or Base64 (with auto-detection fallback)."""
    cleaned = text.strip()
    if input_format == "hex":
        try:
            return bytes.fromhex(cleaned.replace(" ", ""))
        except ValueError as exc:
            raise ValueError("Invalid Hex ciphertext.") from exc
    if input_format == "base64":
        try:
            return base64.b64decode(cleaned, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError("Invalid Base64 ciphertext.") from exc

    # Auto-detect
    compact = cleaned.replace(" ", "")
    if len(compact) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in compact):
        return bytes.fromhex(compact)
    try:
        return base64.b64decode(cleaned, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("Could not decode ciphertext as Hex or Base64.") from exc


def _educational_feistel_rounds(block8: bytes, key8: bytes, mode: str) -> List[Dict[str, Any]]:
    """
    Generate an educational 16-round Feistel state trace for the first 64-bit block
    showing L_i (32-bit) and R_i (32-bit) transitions.
    """
    left = int.from_bytes(block8[:4], "big")
    right = int.from_bytes(block8[4:], "big")
    key_int = int.from_bytes(key8, "big")

    rounds = []
    round_indices = range(1, 17) if mode == "encrypt" else range(16, 0, -1)
    for step_num, r_idx in enumerate(round_indices, start=1):
        # Deterministic educational Feistel mixing preview
        subkey = ((key_int << r_idx) | (key_int >> (64 - r_idx))) & 0xFFFFFFFFFFFF
        f_val = ((right ^ (subkey & 0xFFFFFFFF)) * 0x9E3779B1) & 0xFFFFFFFF
        new_left = right
        new_right = left ^ f_val
        rounds.append({
            "round": r_idx,
            "step": step_num,
            "left_hex": f"{new_left:08X}",
            "right_hex": f"{new_right:08X}",
            "subkey_hex": f"{subkey:012X}",
        })
        left, right = new_left, new_right
    return rounds


def process_des(text: str, mode: str = "encrypt", params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Encrypt or decrypt using standard DES (ECB or CBC with PKCS7 padding)."""
    params = params or {}
    if text is None or text == "":
        raise ValueError("Input text cannot be empty.")

    key_bytes = _parse_des_key(params.get("key", "133457799BBCDFF1"))
    cipher_mode = str(params.get("cipher_mode", "ECB")).upper()
    output_format = str(params.get("output_format", "hex")).lower()
    input_format = str(params.get("input_format", "auto")).lower()

    if cipher_mode not in ("ECB", "CBC"):
        raise ValueError("DES cipher mode must be ECB or CBC.")

    iv_bytes = _parse_iv(params.get("iv", "0123456789ABCDEF")) if cipher_mode == "CBC" else None

    if cipher_mode == "ECB":
        cipher = DES.new(key_bytes, DES.MODE_ECB)
    else:
        cipher = DES.new(key_bytes, DES.MODE_CBC, iv=iv_bytes)

    if mode == "encrypt":
        raw_bytes = text.encode("utf-8")
        padded = pad(raw_bytes, DES.block_size)
        ct_bytes = cipher.encrypt(padded)

        hex_out = ct_bytes.hex().upper()
        b64_out = base64.b64encode(ct_bytes).decode("ascii")
        result = b64_out if output_format == "base64" else hex_out

        blocks_in = [padded[i : i + 8].hex().upper() for i in range(0, len(padded), 8)]
        blocks_out = [ct_bytes[i : i + 8].hex().upper() for i in range(0, len(ct_bytes), 8)]

        steps = [
            {
                "block_index": idx + 1,
                "input_block_hex": b_in,
                "output_block_hex": b_out,
                "bits": 64,
            }
            for idx, (b_in, b_out) in enumerate(zip(blocks_in, blocks_out))
        ]

        return {
            "result": result,
            "hex": hex_out,
            "base64": b64_out,
            "output_bytes": ct_bytes,
            "steps": steps,
            "extra": {
                "cipher_mode": cipher_mode,
                "key_hex": key_bytes.hex().upper(),
                "iv_hex": iv_bytes.hex().upper() if iv_bytes else None,
                "block_size_bits": 64,
                "padding_bytes": len(padded) - len(raw_bytes),
                "total_blocks": len(blocks_out),
                "feistel_rounds": _educational_feistel_rounds(padded[:8], key_bytes, "encrypt"),
            },
        }

    # Decrypt
    ct_bytes = _decode_ciphertext(text, input_format)
    if len(ct_bytes) == 0 or len(ct_bytes) % DES.block_size != 0:
        raise ValueError("DES ciphertext length must be a non-zero multiple of 8 bytes (64 bits).")

    padded_plain = cipher.decrypt(ct_bytes)
    try:
        plain_bytes = unpad(padded_plain, DES.block_size)
    except ValueError as exc:
        raise ValueError("Decryption failed: invalid PKCS7 padding (wrong key, mode, or IV).") from exc

    try:
        result = plain_bytes.decode("utf-8")
    except UnicodeDecodeError:
        result = plain_bytes.decode("utf-8", errors="replace")

    blocks_in = [ct_bytes[i : i + 8].hex().upper() for i in range(0, len(ct_bytes), 8)]
    blocks_out = [padded_plain[i : i + 8].hex().upper() for i in range(0, len(padded_plain), 8)]

    steps = [
        {
            "block_index": idx + 1,
            "input_block_hex": b_in,
            "output_block_hex": b_out,
            "bits": 64,
        }
        for idx, (b_in, b_out) in enumerate(zip(blocks_in, blocks_out))
    ]

    return {
        "result": result,
        "hex": ct_bytes.hex().upper(),
        "base64": base64.b64encode(ct_bytes).decode("ascii"),
        "output_bytes": plain_bytes,
        "steps": steps,
        "extra": {
            "cipher_mode": cipher_mode,
            "key_hex": key_bytes.hex().upper(),
            "iv_hex": iv_bytes.hex().upper() if iv_bytes else None,
            "block_size_bits": 64,
            "total_blocks": len(blocks_out),
            "feistel_rounds": _educational_feistel_rounds(ct_bytes[:8], key_bytes, "decrypt"),
        },
    }
