"""Metadata and ready-to-try interactive presets for all 7 cryptographic algorithms."""

from typing import List, Dict, Any, Optional


ALGORITHMS_META: List[Dict[str, Any]] = [
    {
        "id": "caesar",
        "category": "classical",
        "supports_decrypt": True,
        "supports_keygen": False,
        "badge": "Shift Cipher",
        "name": {"en": "Caesar Cipher", "ar": "تشفير قيصر (Caesar)"},
        "summary": {
            "en": "Monoalphabetic substitution that shifts each letter by a fixed offset mod 26.",
            "ar": "تشفير استبدالي أحادي الأبجدية يُزيح كل حرف بعدد ثابت معيار 26.",
        },
        "key_spec": {"en": "Integer Shift (0-25)", "ar": "مقدار إزاحة صحيح (0-25)"},
        "security_level": "educational",
        "examples": [
            {
                "label": {"en": "Classic Shift 3", "ar": "إزاحة كلاسيكية 3"},
                "mode": "encrypt",
                "text": "HELLO CRYPTO LAB",
                "params": {"shift": 3},
            },
            {
                "label": {"en": "ROT13", "ar": "تدوير ROT13"},
                "mode": "encrypt",
                "text": "Attack at dawn!",
                "params": {"shift": 13},
            },
        ],
    },
    {
        "id": "playfair",
        "category": "classical",
        "supports_decrypt": True,
        "supports_keygen": False,
        "badge": "5×5 Digraph",
        "name": {"en": "Playfair Cipher", "ar": "تشفير بلاي فير (Playfair)"},
        "summary": {
            "en": "Digraph substitution using a 5×5 key matrix (I/J merged) and pair transformation rules.",
            "ar": "تشفير ثنائي الحروف يعتمد على مصفوفة مفتاح 5×5 (دمج I/J) وقواعد الصف والعمود والمستطيل.",
        },
        "key_spec": {"en": "Alphabetic Keyword", "ar": "كلمة مفتاحية أبجدية"},
        "security_level": "educational",
        "examples": [
            {
                "label": {"en": "MONARCHY Example", "ar": "مثال MONARCHY"},
                "mode": "encrypt",
                "text": "INSTRUMENTS",
                "params": {"key": "MONARCHY"},
            },
            {
                "label": {"en": "BALLOON (Double Letter)", "ar": "كلمة بحرف مكرر BALLOON"},
                "mode": "encrypt",
                "text": "BALLOON",
                "params": {"key": "PLAYFAIR"},
            },
        ],
    },
    {
        "id": "hill",
        "category": "classical",
        "supports_decrypt": True,
        "supports_keygen": False,
        "badge": "Matrix Mod 26",
        "name": {"en": "Hill Cipher", "ar": "تشفير هيل (Hill Cipher)"},
        "summary": {
            "en": "Polygraphic linear-algebra cipher multiplying letter vectors by an invertible matrix mod 26.",
            "ar": "تشفير جبري يضرب متجهات الحروف في مصفوفة قابلة للعكس معيار 26.",
        },
        "key_spec": {"en": "Invertible 2×2 or 3×3 Matrix", "ar": "مصفوفة 2×2 أو 3×3 قابلة للعكس"},
        "security_level": "educational",
        "examples": [
            {
                "label": {"en": "2×2 Matrix [3 3; 2 5]", "ar": "مصفوفة 2×2 [3 3; 2 5]"},
                "mode": "encrypt",
                "text": "HELP",
                "params": {"size": 2, "key": "3 3 2 5"},
            },
            {
                "label": {"en": "3×3 Keyword GYBNQKURP", "ar": "مصفوفة 3×3 GYBNQKURP"},
                "mode": "encrypt",
                "text": "ACT",
                "params": {"size": 3, "key": "GYBNQKURP"},
            },
        ],
    },
    {
        "id": "des",
        "category": "symmetric",
        "supports_decrypt": True,
        "supports_keygen": True,
        "badge": "64-bit Feistel",
        "name": {"en": "DES Cipher", "ar": "تشفير DES القياسي"},
        "summary": {
            "en": "Data Encryption Standard operating on 64-bit blocks across 16 Feistel rounds with a 56-bit effective key.",
            "ar": "خوارزمية التشفير القياسية على بلوكات 64-بت عبر 16 جولة Feistel بمفتاح 8 بايت.",
        },
        "key_spec": {"en": "8-Byte Key (or 16 Hex)", "ar": "مفتاح 8 بايت (أو 16 رمز Hex)"},
        "security_level": "legacy",
        "examples": [
            {
                "label": {"en": "DES ECB Hex Key", "ar": "مثال DES وضع ECB"},
                "mode": "encrypt",
                "text": "CryptoLab64",
                "params": {
                    "key": "133457799BBCDFF1",
                    "cipher_mode": "ECB",
                    "output_format": "hex",
                },
            },
            {
                "label": {"en": "DES CBC + Base64", "ar": "مثال DES وضع CBC"},
                "mode": "encrypt",
                "text": "Symmetric Block Test",
                "params": {
                    "key": "SecretK8",
                    "cipher_mode": "CBC",
                    "iv": "0123456789ABCDEF",
                    "output_format": "base64",
                },
            },
        ],
    },
    {
        "id": "aes",
        "category": "symmetric",
        "supports_decrypt": True,
        "supports_keygen": True,
        "badge": "128-bit SPN",
        "name": {"en": "AES Cipher", "ar": "تشفير AES المتقدم"},
        "summary": {
            "en": "Advanced Encryption Standard (128/192/256-bit) transforming 4×4 state matrices with Hex & Base64 output.",
            "ar": "معيار التشفير المتقدم (128/192/256 بت) لتحويل مصفوفات الحالة 4×4 مع عرض Hex و Base64.",
        },
        "key_spec": {"en": "16 / 24 / 32-Byte Key", "ar": "مفتاح 16 / 24 / 32 بايت"},
        "security_level": "modern",
        "examples": [
            {
                "label": {"en": "AES-128 CBC", "ar": "مثال AES-128 وضع CBC"},
                "mode": "encrypt",
                "text": "CryptoLabAES128",
                "params": {
                    "key_size": 128,
                    "key": "MySecretAESKey16",
                    "cipher_mode": "CBC",
                    "iv": "000102030405060708090A0B0C0D0E0F",
                    "output_format": "hex",
                },
            },
            {
                "label": {"en": "AES-256 ECB Hex", "ar": "مثال AES-256 وضع ECB"},
                "mode": "encrypt",
                "text": "High Security Block",
                "params": {
                    "key_size": 256,
                    "key": "0123456789ABCDEF0123456789ABCDEF0123456789ABCDEF0123456789ABCDEF",
                    "cipher_mode": "ECB",
                    "output_format": "hex",
                },
            },
        ],
    },
    {
        "id": "rsa",
        "category": "asymmetric",
        "supports_decrypt": True,
        "supports_keygen": True,
        "badge": "Public Key",
        "name": {"en": "RSA Cryptosystem", "ar": "تشفير RSA غير المتماثل"},
        "summary": {
            "en": "Asymmetric cryptography generating primes p, q, modulus n, Euler totient φ(n), and public/private keys (e, d).",
            "ar": "تشفير غير متماثل يولّد الأعداد الأولية p, q والمعامل n ودالة أويلر φ(n) والمفتاحين العام والخاص (e, d).",
        },
        "key_spec": {"en": "Public (e, n) & Private (d, n)", "ar": "عام (e, n) وخاص (d, n)"},
        "security_level": "modern",
        "examples": [
            {
                "label": {"en": "Textbook Primes (61, 53)", "ar": "أعداد أولية كلاسيكية (61, 53)"},
                "mode": "encrypt",
                "text": "RSA!",
                "params": {"p": 61, "q": 53, "n": 3233, "phi_n": 3120, "e": 17, "d": 2753},
            }
        ],
    },
    {
        "id": "hash",
        "category": "hashing",
        "supports_decrypt": False,
        "supports_keygen": False,
        "badge": "One-Way Digest",
        "name": {"en": "Cryptographic Hashing", "ar": "دوال الهاش (SHA-256 / MD5)"},
        "summary": {
            "en": "Deterministic one-way digest functions (SHA-256 & MD5) demonstrating extreme Avalanche Effect.",
            "ar": "دوال تجزئة أحادية الاتجاه (SHA-256 و MD5) لإظهار تأثير الانهيار الجليدي (Avalanche Effect).",
        },
        "key_spec": {"en": "Keyless (SHA-256 / MD5)", "ar": "بدون مفتاح (SHA-256 / MD5)"},
        "security_level": "modern",
        "examples": [
            {
                "label": {"en": "SHA-256 Avalanche Test", "ar": "اختبار SHA-256"},
                "mode": "hash",
                "text": "CryptoLab",
                "params": {"variant": "SHA-256", "output_format": "hex"},
            },
            {
                "label": {"en": "MD5 Digest", "ar": "ملخص MD5"},
                "mode": "hash",
                "text": "CryptoLab",
                "params": {"variant": "MD5", "output_format": "hex"},
            },
        ],
    },
]


def get_all_algorithms() -> List[Dict[str, Any]]:
    """Return metadata for all 7 supported algorithms."""
    return ALGORITHMS_META


def get_algorithm_by_id(algo_id: str) -> Optional[Dict[str, Any]]:
    """Find algorithm metadata by its unique string identifier."""
    target = (algo_id or "").strip().lower()
    for item in ALGORITHMS_META:
        if item["id"] == target:
            return item
    return None
