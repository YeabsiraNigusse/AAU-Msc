def gcd(a: int, b: int) -> int:
    """Find the greatest common divisor using Euclid's algorithm."""
    a, b = abs(a), abs(b)
    if b == 0:
        return a

    while True:
        remainder = a % b
        if remainder == 0:
            return b
        a, b = b, remainder


def lcm(a: int, b: int) -> int:
    """Find the least common multiple using the GCD."""
    if a == 0 or b == 0:
        return 0
    return abs((a // gcd(a, b)) * b)


if __name__ == "__main__":
    for a, b in [(48, 18), (17, 5), (12, 36), (42, 0)]:
        print(f"gcd({a}, {b}) = {gcd(a, b)}")
        print(f"lcm({a}, {b}) = {lcm(a, b)}")
