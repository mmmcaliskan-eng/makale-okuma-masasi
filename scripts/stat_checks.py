"""Raporlanan tablolardan iç tutarlılık hesapları (scipy gerekmez).

Yalnızca standart kütüphane kullanır.
  from stat_checks import *
  check_p(rows)            # rows: [(etiket, katsayı, SE, raporlanan_p, df)], df: DK için T-1, küme için G-1, None = normal
  check_stars(rows)        # yalnızca yıldızla verilen katsayılar: [(etiket, b, se, df, "**")]
  ci(b, se, df)            # normal ve t güven aralığı
  mde(se, mean, df)        # %80 güç, %5 düzey; log puan başına ve log(2) (iki katı) için
  long_run(b, rho, se_rho) # uzun dönem çarpan; rho'nun %95 GA'sı 1'i içeriyorsa uyarır
  me_line(b1, center, (x1, me1), (x2, me2))  # marjinal etki uçlarından ham β3'ü geri çözer
Gözlem sayılarını ayrıca elle kurun: N = ülke × yıl − bilinen eksikler; gecikme/fark modellerinde her ülkenin ilk gözlemi düşer.
"""
import math
def _tpdf_int(x, df, n=20001):
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    h = abs(x) / (n - 1); s = 0.0
    for i in range(n):
        v = c * (1 + (i * h) ** 2 / df) ** (-(df + 1) / 2)
        s += v * (0.5 if i in (0, n - 1) else 1)
    return s * h
def p_t(t, df): return 2 * (0.5 - _tpdf_int(t, df)) if df else math.erfc(abs(t) / math.sqrt(2))
def t_crit(df, p=0.975):
    if not df: return {0.975: 1.959964, 0.8: 0.841621}[p]
    lo, hi = 0.0, 20.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if 0.5 + _tpdf_int(mid, df, 4001) < p: lo = mid
        else: hi = mid
    return (lo + hi) / 2
def star(p): return '***' if p < .01 else '**' if p < .05 else '*' if p < .1 else ''
def check_p(rows, tol=0.01):
    for l, b, se, pr, df in rows:
        t = b / se; p = p_t(t, df); flag = 'KONTROL' if abs(p - pr) > tol else ''
        print(f'{l:22s} t={t:7.3f} p_rap={pr:.3f} p_hes={p:.3f} {flag}')
def check_stars(rows):
    for l, b, se, df, rep in rows:
        p = p_t(b / se, df); s = star(p)
        print(f'{l:22s} p={p:.4f} hesap={s or "-":3s} tablo={rep:3s} {"KONTROL" if s != rep else ""}')
def ci(b, se, df=None):
    zn = 1.959964; zt = t_crit(df) if df else zn
    return {'normal': (b - zn * se, b + zn * se), 't': (b - zt * se, b + zt * se)}
def mde(se, mean=None, df=None):
    k = t_crit(df, .975) + t_crit(df, .8); m = k * se
    out = {'log_puan_basina': m, 'iki_kati': m * math.log(2)}
    if mean: out['ortalamanin_yuzdesi'] = 100 * m * math.log(2) / mean
    return out
def long_run(b, rho, se_rho=None):
    out = {'uzun_donem': b / (1 - rho), 'kendi_kisa_donemine_orani': 1 / (1 - rho)}
    if se_rho:
        lo, hi = rho - 1.96 * se_rho, rho + 1.96 * se_rho; out['rho_GA'] = (lo, hi)
        if lo <= 1 <= hi: out['UYARI'] = "rho'nun GA'sı 1'i içeriyor: delta yöntemi geçersiz; birinci fark / yerel projeksiyon önerin"
    return out
def me_line(b1, center, p1, p2):
    (x1, m1), (x2, m2) = p1, p2
    b3 = (m2 - m1) / (x2 - x1); return {'beta3_ham': b3, 'sifir_kesisimi': center - b1 / b3}
