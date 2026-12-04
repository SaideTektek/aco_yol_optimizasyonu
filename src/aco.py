"""Gezgin satıcı problemi için Karınca Kolonisi Algoritması."""
import numpy as np


def tur_uzunlugu(tur, D):
    """Başlangıca dönüşü de içeren tur uzunluğu."""
    return sum(D[a][b] for a, b in zip(tur, tur[1:] + tur[:1]))


def aco(D, karinca=20, iterasyon=100, alfa=1.0, beta=3.0, buharlasma=0.5, Q=100.0, seed=None):
    D = np.asarray(D, dtype=float)
    n = len(D)
    rng = np.random.default_rng(seed)
    eta = 1.0 / np.maximum(D, 1e-9)          # sezgisel bilgi: yakın nokta daha çekici
    np.fill_diagonal(eta, 0)
    tau = np.ones((n, n))                    # başlangıç feromonu
    en_iyi, en_uzun, gecmis = None, np.inf, []
    for _ in range(iterasyon):
        turlar = []
        for _k in range(karinca):
            tur = [0]                        # her karınca merkezden (0) başlar
            kalan = list(range(1, n))
            while kalan:
                i = tur[-1]
                p = tau[i, kalan] ** alfa * eta[i, kalan] ** beta
                p = p / p.sum() if p.sum() > 0 else None
                j = int(rng.choice(kalan, p=p))
                tur.append(j)
                kalan.remove(j)
            L = tur_uzunlugu(tur, D)
            turlar.append((tur, L))
            if L < en_uzun:
                en_iyi, en_uzun = tur, L
        tau *= 1 - buharlasma                # buharlaşma
        for tur, L in turlar:                # feromon bırakma
            for a, b in zip(tur, tur[1:] + tur[:1]):
                tau[a, b] += Q / L
                if not np.isclose(D[a, b], D[b, a]):
                    continue                 # tek yönlü farklı mesafede sadece gidiş yönü
                tau[b, a] += Q / L
        tau = np.maximum(tau, 1e-12)
        gecmis.append(float(en_uzun))
    return en_iyi, float(en_uzun), gecmis
