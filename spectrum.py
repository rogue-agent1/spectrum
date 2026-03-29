#!/usr/bin/env python3
"""Spectrum analyzer. Zero dependencies."""
import math, sys

def _fft(x):
    N = len(x)
    if N <= 1: return x
    if N % 2 != 0:
        return [sum(x[n]*complex(math.cos(-2*math.pi*k*n/N), math.sin(-2*math.pi*k*n/N)) for n in range(N)) for k in range(N)]
    even, odd = _fft(x[::2]), _fft(x[1::2])
    T = [complex(math.cos(-2*math.pi*k/N), math.sin(-2*math.pi*k/N))*odd[k] for k in range(N//2)]
    return [even[k]+T[k] for k in range(N//2)] + [even[k]-T[k] for k in range(N//2)]

def analyze(samples, sample_rate):
    N = len(samples)
    # Pad to next power of 2
    p2 = 1
    while p2 < N: p2 *= 2
    padded = [complex(s) for s in samples] + [0j]*(p2-N)
    X = _fft(padded)
    freqs = [k*sample_rate/p2 for k in range(p2//2)]
    mags = [abs(X[k])*2/p2 for k in range(p2//2)]
    return freqs, mags

def peak_frequency(samples, sample_rate):
    freqs, mags = analyze(samples, sample_rate)
    idx = mags.index(max(mags[1:]))  # skip DC
    return freqs[idx]

def spectral_centroid(freqs, mags):
    total = sum(mags)
    if total == 0: return 0
    return sum(f*m for f, m in zip(freqs, mags)) / total

def bandwidth(freqs, mags, threshold=0.5):
    peak = max(mags)
    cutoff = peak * threshold
    active = [f for f, m in zip(freqs, mags) if m >= cutoff]
    return max(active) - min(active) if active else 0

def ascii_spectrum(freqs, mags, width=60, height=15, max_freq=None):
    if max_freq:
        pairs = [(f,m) for f,m in zip(freqs, mags) if f <= max_freq]
        freqs = [p[0] for p in pairs]
        mags = [p[1] for p in pairs]
    step = max(1, len(mags)//width)
    bars = [max(mags[i:i+step]) for i in range(0, len(mags), step)][:width]
    mx = max(bars) if bars else 1
    lines = []
    for row in range(height, 0, -1):
        th = mx * row / height
        lines.append("".join("█" if b >= th else " " for b in bars))
    return "\n".join(lines)

if __name__ == "__main__":
    sr = 8000
    samples = [math.sin(2*math.pi*440*t/sr) + 0.5*math.sin(2*math.pi*880*t/sr) for t in range(sr)]
    freqs, mags = analyze(samples, sr)
    pf = peak_frequency(samples, sr)
    print(f"Peak: {pf:.0f} Hz")
    print(ascii_spectrum(freqs, mags, max_freq=2000))
