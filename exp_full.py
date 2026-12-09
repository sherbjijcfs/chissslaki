import os
import sys
import time
import math
import subprocess
from collections import Counter

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
except ImportError:
    subprocess.check_call(
        [sys.executable, '-m', 'pip', 'install', 'matplotlib'])
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

import lab_1 as l1

OUT = os.path.dirname(os.path.abspath(__file__))

# 6.1
print('Проверочная таблица')
for p in [(2, 7, 4), (2, 7, 3), (3, 11, 1), (0, 7, 0), (0, 7, 1)]:
    print(f'p={p} -> naive={l1.count_naive(*p)}, fastpow={l1.count_fastpow(*p)}, iter={l1.count_iter(*p)}')

# 6.2
print('\nЗамеры времени (a=2, c=1)')
bs = [100, 300, 1000, 3000, 10000]
times = {k: [] for k in ('naive', 'fastpow', 'iter')}
for b in bs:
    for name, fn in [('naive', l1.count_naive), ('fastpow', l1.count_fastpow), ('iter', l1.count_iter)]:
        t0 = time.perf_counter()
        fn(2, b, 1)
        times[name].append(time.perf_counter() - t0)
    print(
        f'b={b:<5}: naive={times['naive'][-1]:.5f}s | fastpow={times['fastpow'][-1]:.5f}s | iter={times['iter'][-1]:.5f}s')


def lin_slope(xs, ys):
    lx = [math.log(x) for x in xs]
    ly = [math.log(max(y, 1e-12)) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((x - mx) * (y - my) for x, y in zip(lx, ly)) / sum((x - mx) ** 2 for x in lx)


plt.figure(figsize=(6.4, 4.4))
for name, vals in times.items():
    sl = lin_slope(bs[2:], vals[2:])
    plt.loglog(bs, vals, 'o-', label=f'count_{name} (наклон ≈ {sl:.2f})')
plt.xlabel('b')
plt.ylabel('время, с')
plt.grid(
    True, which='both', alpha=0.3)
plt.legend()
plt.title('Время работы (a = 2, c = 1), полный диапазон')
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'time.png'), dpi=160)
plt.close()

print(
    f'При b=10^4 count_naive медленнее count_iter в {times['naive'][-1]/times['iter'][-1]:.1f} раз.')
print(
    f'Экстраполяция count_naive при b=10^5: ~{times['naive'][-1]*100:.1f} с.')

# 7.2
print('Примеры скачков при возмущении c, a, b')
jumps = {k: [] for k in ('c', 'a', 'b')}
for b in (7, 11, 13, 17):
    for a in (2, 3, 5):
        for c in range(b):
            p = (a, b, c)
            n0 = l1.count_iter(*p)
            for lab, q in l1.perturbations(p):
                n1 = l1.count_iter(*q)
                if abs(n1 - n0) >= 2 and len(jumps[lab[0]]) < 3:
                    jumps[lab[0]].append((p, q, n0, n1))
for k, items in jumps.items():
    print(f'Скачки по {k}: {items}')

# 7.2
print('\nk_lab для 10 точек')
pts10 = [(2, 7, 4), (2, 7, 3), (3, 11, 1), (3, 11, 2), (5, 13, 8),
         (2, 13, 0), (3, 17, 9), (5, 17, 1), (2, 17, 16), (3, 17, 0)]
res10 = [(p, l1.count_iter(*p), l1.k_lab(l1.count_iter, p)) for p in pts10]
for p, n0, k in res10:
    print(f'p={p}, N={n0}, k_lab={k:.2f}')
best10 = max(res10, key=lambda x: x[2])
print(f'Наибольшая оценка: {best10[2]:.2f} в точке {best10[0]}')

# 7.2
print("\nПереходы N(p)=0 -> N(p') > 0")
zero_jumps = []
for b in (7, 11, 13, 17):
    for a in (2, 3, 5):
        for c in range(b):
            p = (a, b, c)
            if l1.count_iter(*p) == 0:
                for lab, q in l1.perturbations(p):
                    n1 = l1.count_iter(*q)
                    if n1 > 0 and len(zero_jumps) < 3:
                        zero_jumps.append(
                            (p, q, n1, l1.sensitivity(l1.count_iter, p, q)))
for p, q, n1, s_reg in zero_jumps:
    print(f"p={p} -> p'={q}: N(p)=0, N(p')={n1}, S_strict=+inf, S_reg={s_reg:.2f}")

print('\nМини-исследование b <= 50')
hist = Counter()
best_k = (0.0, None)
stable_pt = None
frac_b = {}

for b in range(2, 51):
    changed = 0
    for a in range(b):
        for c in range(b):
            p = (a, b, c)
            n0 = l1.count_iter(*p)
            hist[n0] += 1
            k = l1.k_lab(l1.count_iter, p)
            if k > best_k[0]:
                best_k = (k, p)
            if k == 0 and stable_pt is None:
                stable_pt = p
            if any(l1.count_iter(*q) != n0 for _, q in l1.perturbations(p)):
                changed += 1
    frac_b[b] = changed / (b * b)

print(
    f'Точек с N=0: {hist[0]}, точек с N>=2: {sum(v for k, v in hist.items() if k >= 2)}')
print(
    f'Макс. k_lab={best_k[0]:.2f} в точке {best_k[1]}; пример устойчивой точки: {stable_pt}')

plt.figure(figsize=(6.4, 4.0))
plt.bar(list(hist.keys()), list(hist.values()), width=0.8)
plt.yscale('log')
plt.xlabel('N(a, b, c)')
plt.ylabel('число точек (лог. шкала)')
plt.title('Распределение N по всем (a, b, c) при b ≤ 50')
plt.grid(True, axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'hist.png'), dpi=160)
plt.close()

plt.figure(figsize=(6.4, 4.0))
plt.plot(list(frac_b.keys()), list(frac_b.values()), 'k-o', ms=3)
plt.xlabel('b')
plt.ylabel('доля точек с ΔN ≠ 0')
plt.ylim(0, 1.02)
plt.title('Доля точек с ΔN ≠ 0 в зависимости от b')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'frac.png'), dpi=160)
plt.close()

print(f'Графики сохранены в папку: {OUT}')
