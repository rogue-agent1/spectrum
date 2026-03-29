from spectrum import analyze, peak_frequency, spectral_centroid
import math
sr = 4000
samples = [math.sin(2*math.pi*500*t/sr) for t in range(sr)]
pf = peak_frequency(samples, sr)
assert abs(pf - 500) < 10, f"Peak at {pf}"
freqs, mags = analyze(samples, sr)
sc = spectral_centroid(freqs, mags)
assert sc > 0
print("Spectrum tests passed")