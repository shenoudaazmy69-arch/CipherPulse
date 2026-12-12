"""Mathematical helpers for RSA, Hill Cipher, and modular arithmetic."""

import random
from typing import List, Tuple, Dict, Any


def gcd(a: int, b: int) -> int:
    """Return the greatest common divisor of a and b."""
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """Return (g, x, y) such that a*x + b*y = g = gcd(a, b)."""
    if a == 0:
        return b, 0, 1
    g, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return g, x, y


def mod_inverse(a: int, m: int) -> int:
    """Compute modular multiplicative inverse of a modulo m."""
    if m <= 0:
        raise ValueError("Modulus must be a positive integer.")
    a_mod = a % m
    g, x, _ = extended_gcd(a_mod, m)
    if g != 1:
        raise ValueError(f"Modular inverse does not exist because gcd({a_mod}, {m}) = {g} != 1.")
    return x % m


def is_prime(n: int, k: int = 12) -> bool:
    """Test primality of integer n using trial division and Miller-Rabin."""
    if n < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small_primes:
        if n == p:
            return True
        if n % p == 0:
            return False

    # Write n - 1 as d * 2^r
    r = 0
    d = n - 1
    while d % 2 == 0:
        r += 1
        d //= 2

    rng = random.SystemRandom()
    for _ in range(k):
        a = rng.randrange(2, n - 1)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def generate_prime(bits: int = 16, exclude: int = None) -> int:
    """Generate a random prime number with the requested bit length."""
    if bits < 4:
        raise ValueError("Prime bit size must be at least 4 bits.")
    rng = random.SystemRandom()
    while True:
        candidate = rng.getrandbits(bits)
        # Ensure exact bit length and odd candidate
        candidate |= (1 << (bits - 1)) | 1
        if exclude is not None and candidate == exclude:
            continue
        if is_prime(candidate):
            return candidate


def matrix_determinant(matrix: List[List[int]]) -> int:
    """Compute exact integer determinant for a 2x2 or 3x3 matrix."""
    size = len(matrix)
    if size == 2:
        return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    if size == 3:
        a, b, c = matrix[0]
        d, e, f = matrix[1]
        g, h, i = matrix[2]
        return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    raise ValueError("Only 2x2 and 3x3 matrices are supported.")


def _matrix_adjugate(matrix: List[List[int]]) -> List[List[int]]:
    """Compute the classical adjugate matrix for a 2x2 or 3x3 matrix."""
    size = len(matrix)
    if size == 2:
        return [
            [matrix[1][1], -matrix[0][1]],
            [-matrix[1][0], matrix[0][0]],
        ]
    if size == 3:
        adj = [[0] * 3 for _ in range(3)]
        for r in range(3):
            for c in range(3):
                minor = [
                    [matrix[mr][mc] for mc in range(3) if mc != c]
                    for mr in range(3)
                    if mr != r
                ]
                cofactor = ((-1) ** (r + c)) * (
                    minor[0][0] * minor[1][1] - minor[0][1] * minor[1][0]
                )
                adj[c][r] = cofactor
        return adj
    raise ValueError("Only 2x2 and 3x3 matrices are supported.")


def matrix_mod_inverse(matrix: List[List[int]], mod: int = 26) -> Dict[str, Any]:
    """Compute modular matrix inverse and intermediate mathematical details."""
    det = matrix_determinant(matrix)
    det_mod = det % mod
    g = gcd(det_mod, mod)
    if det_mod == 0 or g != 1:
        raise ValueError(
            f"Matrix is not invertible mod {mod}: det = {det}, det mod {mod} = {det_mod}, gcd({det_mod}, {mod}) = {g}."
        )

    det_inv = mod_inverse(det_mod, mod)
    adj = _matrix_adjugate(matrix)
    adj_mod = [[val % mod for val in row] for row in adj]
    inv = [[(det_inv * val) % mod for val in row] for row in adj_mod]

    return {
        "determinant": det,
        "determinant_mod": det_mod,
        "determinant_inverse": det_inv,
        "adjugate": adj_mod,
        "inverse": inv,
    }
