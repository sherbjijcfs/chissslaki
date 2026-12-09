K = 500


def count_naive(a: int, b: int, c: int) -> int:
    counter = 0
    for y in range(b):
        r = 1
        for _ in range(y):
            r = r * a % b
        if r == c:
            counter += 1
    return counter


def count_fastpow(a: int, b: int, c: int) -> int:
    return sum(pow(a, y, b) == c for y in range(b))


def count_iter(a: int, b: int, c: int) -> int:
    counter, current = 0, 1 % b
    for _ in range(b):
        if current == c:
            counter += 1
        current = (current * a) % b
    return counter


def set_y(b):
    return sorted({i * (b - 1) // (K - 1) for i in range(K)})

def count_sp_naive(a: int, b: int, c: int) -> int:
    counter = 0
    for y in set_y(b):
        r = 1
        for _ in range(y):
            r = (r * a) % b
        if r == c:
            counter += 1
    return counter

def count_sp_fastpow(a: int, b: int, c: int) -> int:
    return sum(pow(a, y, b) == c for y in set_y(b))

def count_sp_iter(a: int, b: int, c: int) -> int:
    Y = set(set_y(b))
    counter, current = 0, 1 % b
    for y in range(b):
        if y in Y and current == c:
            counter += 1
        current = (current * a) % b
    return counter

def perturbations(p):
    a, b, c = p
    res = [(f'a{d:+d}', ((a + d) % b, b, c)) for d in (-1, 1)]
    res += [(f'c{d:+d}', (a, b, (c + d) % b)) for d in (-1, 1)]
    res += [(f'b{d:+d}', (a % (b + d), b + d, c % (b + d))) for d in (-1, 1) if b + d >= 2]
    return res

def changing_parameters(p, q):
    return max(abs(qi - pi) / max(abs(pi), 1) for pi, qi in zip(p, q))

def sensitivity(func, p, q):
    d = changing_parameters(p, q)
    return 0 if d == 0 else abs(func(*q) - func(*p)) / max(func(*p), 1) / d

def k_lab(func, p):
    return max((sensitivity(func, p, q) for _, q in perturbations(p)), default=0)
