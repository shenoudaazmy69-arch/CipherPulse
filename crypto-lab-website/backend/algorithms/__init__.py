"""Registry and unified dispatcher for all 7 cryptographic algorithms."""

from typing import Dict, Any, Callable

from .classical.caesar import process_caesar
from .classical.playfair import process_playfair
from .classical.hill import process_hill
from .symmetric.des import process_des
from .symmetric.aes import process_aes
from .asymmetric.rsa import process_rsa
from .hashing.hash_algo import process_hash


ALGORITHM_HANDLERS: Dict[str, Callable[..., Dict[str, Any]]] = {
    "caesar": process_caesar,
    "playfair": process_playfair,
    "hill": process_hill,
    "des": process_des,
    "aes": process_aes,
    "rsa": process_rsa,
    "hash": process_hash,
}


def run_algorithm(
    algo_id: str,
    text: str,
    mode: str = "encrypt",
    params: Dict[str, Any] = None,
) -> Dict[str, Any]:
    """Dispatch execution to the requested algorithm handler."""
    key = (algo_id or "").strip().lower()
    handler = ALGORITHM_HANDLERS.get(key)
    if handler is None:
        raise ValueError(f"Unknown algorithm '{algo_id}'.")
    return handler(text=text, mode=mode, params=params or {})
