def is_prime(n: int) -> bool:
    """Return True if n is prime."""
    if n < 2:
        return False

    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


if __name__ == "__main__":
    for n in [-5, 0, 1, 2, 3, 4, 17, 25, 49, 97, 100]:
        print(f"is_prime({n}) = {is_prime(n)}")
