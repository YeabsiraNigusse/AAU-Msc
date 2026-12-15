def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """Return (g, x, y) such that a*x + b*y = g = gcd(a, b)."""
    # Each remainder is a*x + b*y using the original inputs.
    r0, r1 = a, b
    x0, x1 = 1, 0
    y0, y1 = 0, 1

    while r1 != 0:
        q = r0 // r1
        r0, r1 = r1, r0 % r1
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1

    if r0 < 0:
        return -r0, -x0, -y0
    return r0, x0, y0


if __name__ == "__main__":
    for a, b in [(48, 18), (17, 5), (12, 36), (42, 0)]:
        g, x, y = extended_gcd(a, b)
        print(f"{a} * ({x}) + {b} * ({y}) = {g}")
