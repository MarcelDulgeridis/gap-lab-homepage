# Ton-Skizze zum Imagefilm: ruhige Fläche, leise Töne zu den Titeln. Rein gerechnet (numpy), keine fremden Aufnahmen.
# python3 ton.py <ausgabe.wav>
import sys, wave, numpy as np
SR, DAUER = 48000, 90.4
N = int(round(SR * DAUER)); rng = np.random.default_rng(7)
mix = np.zeros((2, N + SR * 8), np.float32); hall_in = np.zeros_like(mix)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def bogen(n, an, ab):
    e = np.ones(n, np.float32); a, b = min(int(an * SR), n // 2), min(int(ab * SR), n // 2)
    e[:a] = 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a); e[n - b:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(b) / b); return e
def lege(ziel, t0, sig):
    i = int(t0 * SR); ziel[:, i:i + sig.shape[1]] += sig

# ---------- Fläche: Akkorde (MIDI), jeweils weich ein- und ausgeblendet ----------
AK = {"Dm9": [38, 45, 53, 57, 64], "Bbmaj7": [34, 41, 50, 57, 62], "Gm7": [43, 50, 58, 62, 65], "F": [41, 48, 57, 60, 67], "C": [36, 43, 52, 55, 62],
      "Am7": [45, 52, 60, 64, 67], "Bb": [46, 53, 58, 62, 65], "C2": [48, 55, 60, 64, 67], "F2": [41, 53, 57, 60, 65, 69]}
FOLGE = [(0.0, "Dm9"), (7.6, "Bbmaj7"), (15.2, "Gm7"), (23.0, "F"), (26.9, "C"), (30.5, "Bb"),
         (33.6, "F"), (36.8, "Gm7"), (40.3, "Am7"), (43.8, "Bb"), (47.3, "C2"),
         (51.4, "Dm9"), (55.1, "Bbmaj7"), (58.6, "F"), (61.8, "F"), (65.05, "C"), (66.8, "Dm9"), (68.55, "Bbmaj7"), (70.3, "C"),
         (72.4, "Bbmaj7"), (76.0, "F"), (78.2, "C2"), (82.0, "F2"), (DAUER, None)]
for (t0, name), (t1, _) in zip(FOLGE, FOLGE[1:]):
    kurz = t1 - t0 < 2.5; an, ab = (0.7, 2.2) if kurz else (1.6, 3.2)
    n = int((t1 - t0 + ab) * SR); t = np.arange(n, dtype=np.float32) / SR; env = bogen(n, an, ab)
    sig = np.zeros((2, n), np.float32)
    noten = AK[name] + [m + 12 for m in AK[name][-2:]]          # die beiden oberen Stimmen leise eine Oktave höher
    for k, m in enumerate(noten):
        hoch = k >= len(AK[name]); f = hz(m); laut = 0.42 if k == 0 else 0.2 if hoch else 0.6 * 0.95 ** k; ob = 2 if k == 0 else 3 if hoch else 6
        schweb = 1 + 0.14 * np.sin(2 * np.pi * (0.09 + 0.03 * k) * t + rng.uniform(0, 6.28))
        for seite, cent in ((0, -4.0), (1, 4.0)):
            ff = f * 2 ** (cent / 1200); s = np.zeros(n, np.float32)
            for h in range(1, ob + 1): s += np.sin(2 * np.pi * ff * h * t + rng.uniform(0, 6.28)).astype(np.float32) / h ** (1.9 if k == 0 else 1.35)
            pan = 0.5 + (0.22 if seite else -0.22) * (1 if k % 2 else -1) * (k > 0)
            sig[0] += s * schweb * laut * (1 - pan); sig[1] += s * schweb * laut * pan
    sig *= env * 0.11; lege(mix, t0, sig); lege(hall_in, t0, sig * 0.55)

# ---------- Leise Töne zu den Titeln ----------
def ton(t0, m, laut=1.0, pan=0.5, tau=0.7):
    n = int(tau * 7 * SR); t = np.arange(n, dtype=np.float32) / SR; f = hz(m)
    s = np.exp(-t / tau) * (np.sin(2 * np.pi * f * t) + 0.32 * np.exp(-t / (tau * 0.45)) * np.sin(2 * np.pi * 2 * f * t) + 0.1 * np.exp(-t / (tau * 0.25)) * np.sin(2 * np.pi * 3.01 * f * t))
    s[:240] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(240) / 240); s = (s * 0.13 * laut).astype(np.float32)
    st = np.stack([s * (1 - pan), s * pan]); lege(mix, t0, st * 0.7); lege(hall_in, t0, st)
    for i, v in ((1, 0.33), (2, 0.14)): lege(hall_in, t0 + 0.36 * i, np.stack([s * pan, s * (1 - pan)]) * v)   # Echo, Seiten getauscht
TOENE = [(1.0, 74, .8, .3), (1.8, 77, .8, .7), (2.7, 81, 1, .5),                    # Beschlossen, Gelebt, THE GAP Lab
         (5.5, 69, .7, .4), (10.6, 74, .7, .6), (12.4, 81, .9, .5),                  # Raum, Lücke, Würfel steigt
         (15.3, 70, .8, .4), (16.1, 74, .5, .6), (16.8, 72, .5, .4), (17.5, 70, .5, .6), (18.2, 69, .5, .4), (18.9, 67, .5, .6),   # Wo hakt es?
         (23.1, 72, .8, .5), (24.6, 77, .9, .6), (26.9, 79, 1, .4), (30.6, 77, .7, .6),   # Würfel fällt, geht auf, Lab, fünf Tage
         (33.7, 72, .9, .4), (36.9, 74, .9, .6), (40.4, 76, .9, .4), (43.9, 77, .9, .6), (47.4, 79, 1, .5),   # fünf Tage steigen an
         (51.8, 69, .7, .5), (55.2, 74, .6, .4), (59.0, 81, 1, .6),                   # Freitag, bleibt auf dem Tisch, Gelebt
         (62.1, 72, .8, .5), (62.95, 77, .7, .4), (64.7, 79, .7, .6), (66.45, 76, .7, .4), (68.2, 74, .7, .6), (69.95, 79, .8, .5),   # fünf Formate
         (72.8, 70, .7, .5), (73.85, 74, .9, .3), (76.05, 77, .9, .5), (78.25, 79, .9, .7),   # am Tisch, drei Partner
         (82.8, 77, 1, .5), (83.5, 81, .9, .4), (85.2, 84, .8, .6)]                    # Schlussbild
for t0, m, laut, pan in TOENE: ton(t0, m, laut, pan)

# ---------- Raum: Faltung mit abklingendem, gedämpftem Rauschen ----------
L = mix.shape[1]; M = int(3.2 * SR); nf = 1 << int(np.ceil(np.log2(L + M)))
fr = np.fft.rfftfreq(M, 1 / SR); tt = np.arange(M) / SR
nass = np.zeros_like(mix)
for c in range(2):
    ir = rng.standard_normal(M) * np.exp(-tt / 0.5); ir = np.fft.irfft(np.fft.rfft(ir) / (1 + (fr / 4200) ** 2) * (fr / (fr + 180)), M)
    ir[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR)); ir /= np.sqrt(np.sum(ir ** 2))
    nass[c] = np.fft.irfft(np.fft.rfft(hall_in[c], nf) * np.fft.rfft(ir, nf), nf)[:L]
aus = (mix + 0.5 * nass)[:, :N]
aus *= bogen(N, 1.8, 1.7)                                   # Film blendet am Ende aus
aus = np.tanh(aus * 1.6) / 1.6                              # weiche Begrenzung
aus *= 10 ** (-3.0 / 20) / np.max(np.abs(aus))             # Spitze bei -3 dBFS
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((aus.T * 32767).astype("<i2").tobytes()); w.close()
print("geschrieben", sys.argv[1], f"{N / SR:.2f} s, Spitze {20 * np.log10(np.max(np.abs(aus))):.1f} dBFS, RMS {20 * np.log10(np.sqrt(np.mean(aus ** 2))):.1f} dBFS")
