"""AES Cipher implementation (AES-128 / 192 / 256) with Hex & Base64 outputs."""

import base64
import binascii
from typing import Dict, Any, List
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


def _parse_aes_key(key_raw: str, key_size_bits: int = 128) -> bytes:
    """Parse AES key (16, 24, or 32 bytes) from UTF-8 or Hex string."""
    key_str = (key_raw or "").strip()
    if not key_str:
        raise ValueError("AES key cannot be empty.")

    expected_bytes = key_size_bits // 8

    # Check if exact hex representation of expected length
    if len(key_str) == expected_bytes * 2 and all(c in "0123456789abcdefABCDEF" for c in key_str):
        return bytes.fromhex(key_str)

    # Also allow valid hex for 128/192/256 even if selector differs? No, guide user clearly:
    key_bytes = key_str.encode("utf-8")
    if len(key_bytes) == expected_bytes:
        return key_bytes

    raise ValueError(
        f"AES-{key_size_bits} requires an exact {expected_bytes}-byte key "
        f"(or {expected_bytes * 2} hex chars). Current length: {len(key_bytes)} bytes."
    )


def _parse_aes_iv(iv_raw: str) -> bytes:
    """Parse a 16-byte (128-bit) IV from 32 hex chars or 16-byte UTF-8 string."""
    iv_str = (iv_raw or "").strip()
    if not iv_str:
        return b"\x00" * 16
    if len(iv_str) == 32 and all(c in "0123456789abcdefABCDEF" for c in iv_str):
        return bytes.fromhex(iv_str)
    iv_bytes = iv_str.encode("utf-8")
    if len(iv_bytes) != 16:
        raise ValueError(
            f"AES CBC IV must be 16 bytes (or 32 hex chars). Current length: {len(iv_bytes)} bytes."
        )
    return iv_bytes


def _decode_ciphertext(text: str, input_format: str) -> bytes:
    """Decode AES ciphertext from Hex or Base64."""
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

    compact = cleaned.replace(" ", "")
    if len(compact) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in compact):
        return bytes.fromhex(compact)
    try:
        return base64.b64decode(cleaned, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("Could not decode ciphertext as Hex or Base64.") from exc


def _bytes_to_state_matrix(block16: bytes) -> List[List[str]]:
    """Convert 16 bytes into AES 4x4 column-major state matrix of hex strings."""
    return [[f"{block16[r + 4 * c]:02X}" for c in range(4)] for r in range(4)]


def process_aes(text: str, mode: str = "encrypt", params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Encrypt or decrypt using standard AES (128/192/256, ECB/CBC)."""
    params = params or {}
    if text is None or text == "":
        raise ValueError("Input text cannot be empty.")

    try:
        key_size_bits = int(params.get("key_size", 128))
    except (TypeError, ValueError):
        raise ValueError("Key size must be 128, 192, or 256.")

    if key_size_bits not in (128, 192, 256):
        raise ValueError("AES key size must be 128, 192, or 256 bits.")

    rounds_map = {128: 10, 192: 12, 256: 14}
    cipher_mode = str(params.get("cipher_mode", "CBC")).upper()
    output_format = str(params.get("output_format", "base64")).lower()
    input_format = str(params.get("input_format", "auto")).lower()

    if cipher_mode not in ("ECB", "CBC"):
        raise ValueError("AES cipher mode must be ECB or CBC.")

    key_bytes = _parse_aes_key(params.get("key", "MySecretAESKey16"), key_size_bits)
    iv_bytes = _parse_aes_iv(params.get("iv", "000102030405060708090A0B0C0D0E0F")) if cipher_mode == "CBC" else None

    if cipher_mode == "ECB":
        cipher = AES.new(key_bytes, AES.MODE_ECB)
    else:
        cipher = AES.new(key_bytes, AES.MODE_CBC, iv=iv_bytes)

    if mode == "encrypt":
        raw_bytes = text.encode("utf-8")
        padded = pad(raw_bytes, AES.block_size)
        ct_bytes = cipher.encrypt(padded)

        hex_out = ct_bytes.hex().upper()
        b64_out = base64.b64encode(ct_bytes).decode("ascii")
        result = hex_out if output_format == "hex" else b64_out

        blocks_in = [padded[i : i + 16] for i in range(0, len(padded), 16)]
        blocks_out = [ct_bytes[i : i + 16] for i in range(0, len(ct_bytes), 16)]

        steps = [
            {
                "block_index": idx + 1,
                "input_block_hex": b_in.hex().upper(),
                "output_block_hex": b_out.hex().upper(),
                "state_in": _bytes_to_state_matrix(b_in),
                "state_out": _bytes_to_state_matrix(b_out),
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
                "variant": f"AES-{key_size_bits}",
                "rounds": rounds_map[key_size_bits],
                "cipher_mode": cipher_mode,
                "key_hex": key_bytes.hex().upper(),
                "iv_hex": iv_bytes.hex().upper() if iv_bytes else None,
                "block_size_bits": 128,
                "padding_bytes": len(padded) - len(raw_bytes),
                "total_blocks": len(blocks_out),
            },
        }

    # Decrypt
    ct_bytes = _decode_ciphertext(text, input_format)
    if len(ct_bytes) == 0 or len(ct_bytes) % AES.block_size != 0:
        raise ValueError("AES ciphertext length must be a non-zero multiple of 16 bytes (128 bits).")

    padded_plain = cipher.decrypt(ct_bytes)
    try:
        plain_bytes = unpad(padded_plain, AES.block_size)
    except ValueError as exc:
        raise ValueError("Decryption failed: invalid PKCS7 padding (check key, mode, or IV).") from exc

    try:
        result = plain_bytes.decode("utf-8")
    except UnicodeDecodeError:
        result = plain_bytes.decode("utf-8", errors="replace")

    blocks_in = [ct_bytes[i : i + 16] for i in range(0, len(ct_bytes), 16)]
    blocks_out = [padded_plain[i : i + 16] for i in range(0, len(padded_plain), 16)]

    steps = [
        {
            "block_index": idx + 1,
            "input_block_hex": b_in.hex().upper(),
            "output_block_hex": b_out.hex().upper(),
            "state_in": _bytes_to_state_matrix(b_in),
            "state_out": _bytes_to_state_matrix(b_out),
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
            "variant": f"AES-{key_size_bits}",
            "rounds": rounds_map[key_size_bits],
            "cipher_mode": cipher_mode,
            "key_hex": key_bytes.hex().upper(),
            "iv_hex": iv_bytes.hex().upper() if iv_bytes else None,
            "block_size_bits": 128,
            "total_blocks": len(blocks_out),
        },
    }
