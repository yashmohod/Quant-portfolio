# Quant-portfolio

A growing collection of quantitative finance models and experiments. Each module lives in its own directory with its own README — open those for implementation details, benchmarks, and results.

---

## Modules

| Module | Path | Focus | Status |
|--------|------|-------|--------|
| Black–Scholes & lattice/MC | [`black-scholes/`](black-scholes/) | Four pricing methods, four execution tiers (Python → Numba → C++ → AVX2 + OpenMP) | Done |
| *(planned)* | — | CUDA Monte Carlo | Paused |
| *(planned)* | — | Additional pricers, VaR, backtests | — |

---

## Repository Layout

```
Quant-portfolio/
├── README.md
├── black-scholes/
│   ├── python/         # analytical, binomial, trinomial, Monte Carlo
│   ├── cpp/            # AVX2 SIMD + OpenMP implementations via pybind11
│   ├── results/        # benchmark plots
│   ├── analysis.ipynb  # convergence + benchmark notebook
│   └── README.md
└── …                   # future modules as sibling directories
```

---

## Research Connection

The Black–Scholes PDE maps to the heat equation under $x = \ln S$ — the same PDE family studied in a co-authored paper on thermal diffusion (*American Journal of Physics*, Vol. 93, 2025, [DOI: 10.1119/5.0269525](https://doi.org/10.1119/5.0269525)). This repository is a direct extension of that work into derivative pricing.