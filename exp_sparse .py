import time
import lab_1 as l1

# 8.3.1
print('Проверка совпадения ответов (k=500, b <= 10^5)')
for b in (100, 1000, 10000, 100000):
    Y = l1.set_y(b)
    y_mid = Y[len(Y) // 2]
    for a in (0, 1, 2, 3, 7):
        for c in {0, 1, pow(a, y_mid, b)}:
            r = (l1.count_sp_naive(a, b, c), l1.count_sp_fastpow(
                a, b, c), l1.count_sp_iter(a, b, c))
            assert len(set(r)) == 1, f'Расхождение при {(a, b, c)}: {r}'
print('Идентичные ответы')

# 8.3.2
print('Таблица времени (k=500, a=2, c=1)')
bs = [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]
rate_naive = None
rate_iter = None

for b in bs:
    t1 = time.perf_counter()
    l1.count_sp_fastpow(2, b, 1)
    tf = time.perf_counter() - t1

    sum_y = sum(l1.set_y(b))
    if rate_naive is None or sum_y / rate_naive <= 60.0:
        t1 = time.perf_counter()
        l1.count_sp_naive(2, b, 1)
        dt = time.perf_counter() - t1
        rate_naive = sum_y / max(dt, 1e-9)
        tn = f'{dt:.5f} с'
    else:
        tn = f'не выполнять (~{sum_y / rate_naive:.1e} с)'

    if rate_iter is None or b / rate_iter <= 60.0:
        t1 = time.perf_counter()
        l1.count_sp_iter(2, b, 1)
        dt = time.perf_counter() - t1
        rate_iter = b / max(dt, 1e-9)
        ti = f'{dt:.5f} с'
    else:
        ti = f'не выполнять (~{b / rate_iter:.1e} с)'

    print(f'b={b:<10} | naive={tn:<28} | fastpow={tf:.5f} с | iter={ti}')

# 8.3.3
print('\nk_lab на больших b')
for b in (10**6, 10**9, 10**12):
    print(
        f'b={b:<10}: k_lab(2, b, 1) = {l1.k_lab(l1.count_sp_fastpow, (2, b, 1)):.2e}')

# 8.3.4
print('\nПроверка b = 10^12, c = 1')
b12 = 10**12
print('N_sp(a, 10^12, 1) для a in [0, 1, 2, 3, 7, 10^12-1]:',
      [l1.count_sp_fastpow(a, b12, 1) for a in (0, 1, 2, 3, 7, b12 - 1)])
