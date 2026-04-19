# Quant-portfolio

A growing collection of **quantitative finance models and experiments**, implemented for learning, validation, and portfolio visibility. Each module lives in its own top-level directory with its own README; this file indexes every module and summarizes its substance so newcomers see the full picture without opening multiple files.

**Today:** European options pricing (Black-Scholes family) — four independent pricing methods, Monte Carlo with variance reduction, analytical Greeks, and full cross-validation. **Next:** more models and tooling will be added as sibling directories — same pattern: code + module README + summary here.

---

## Modules

| Module | Path | Focus | Status |
|--------|------|-------|--------|
| Black-Scholes & lattice/MC | [`black-scholes/`](black-scholes/) | Analytical, binomial, trinomial, Monte Carlo | Done |
| *(planned)* | — | C++ rebuild for performance benchmarking | — |
| *(planned)* | — | e.g. VaR, backtests, other pricers | — |

---

## Black-Scholes (`black-scholes/`)

European options pricing implemented from scratch in Python using four independent approaches. All methods converge to the same fair price, validated with put-call parity, standard error analysis, and Greeks comparison.

### Methods

| Method | File | Status |
|--------|------|--------|
| Closed-form Black-Scholes | `black-scholes/python/analytical.py` | Done |
| Cox-Ross-Rubinstein binomial tree | `black-scholes/python/binomial.py` | Done |
| Trinomial tree | `black-scholes/python/trinomial.py` | Done |
| Monte Carlo (plain + antithetic) | `black-scholes/python/montecarlo.py` | Done |

### What's validated

- **Five pricing methods agree:** analytical, binomial, trinomial, plain MC, and MC with antithetic variates all converge to the same call/put prices.
- **Put-call parity** verified across all methods: C − P = S − Ke^(−rτ).
- **Standard error and 95% confidence intervals** reported for both MC variants; antithetic variates reduce SE by ~30%.
- **Greeks** (Delta, Gamma, Vega, Theta, Rho) computed analytically and via MC finite differences with common random numbers — results match.
- **Convergence plot** on log scale shows trees converging quickly and MC tightening over 10² to 10⁶ paths.

### Sample results

Default parameters: S=100, K=100, r=5%, σ=20%, τ=1 year.

```
           Implementation      Call      Put      C - P   Parity         SE                 95% CI
----------------------------------------------------------------------------------------------------
Python
------
           Analytical         10.45     5.57     4.8771        ✓          —                      —
           Binomial           10.45     5.57     4.8800        ✓          —                      —
           Trinomial          10.45     5.57     4.8800        ✓          —                      —
           Monte Carlo        10.45     5.57     4.8771        ✓     0.0147     [10.42, 10.48]
           MC Antithetic      10.45     5.57     4.8771        ✓     0.0104     [10.43, 10.47]
----------------------------------------------------------------------------------------------------
           Expected C-P                          4.8771                        SE reduction: ~30%
```

```
Greek        Analytical           MC      MC Anti
--------------------------------------------------
Delta          0.636831     0.635929     0.636727
Gamma          0.018762     0.018696     0.018824
Vega          37.524035    37.450364    37.559801
Theta         -6.414028    -6.403523    -6.417580
Rho           53.232482    53.167510    53.229803
```

### Research connection

The Black-Scholes PDE is the same class of problem as the heat equation — the PDE studied in my co-authored work on thermal diffusion in metal rods (*American Journal of Physics*, Vol. 93, Sep 2025, [DOI: 10.1119/5.0269525](https://doi.org/10.1119/5.0269525)). Finite-difference ideas from that research connect directly to lattice methods for derivatives pricing and to the MC finite-difference Greeks computed here. This module is the pricing side of that bridge.

### Roadmap (Black-Scholes)

- [x] Closed-form Black-Scholes
- [x] Binomial tree with convergence plot
- [x] Trinomial tree with convergence plot
- [x] Monte Carlo with antithetic variates
- [x] Five methods on one convergence chart (log scale)
- [x] Put-call parity verification (all methods)
- [x] Standard error + confidence intervals
- [x] Analytical Greeks (Delta, Gamma, Vega, Theta, Rho)
- [x] MC Greeks via finite differences (plain + antithetic)
- [ ] pytest suite (put-call parity, convergence, boundary conditions)
- [ ] C++ rebuild for performance benchmarking

### Dependencies

- NumPy
- SciPy
- Matplotlib (notebook only)

### References

- Hull, J.C. *Options, Futures, and Other Derivatives*
- Sargent, T. & Stachurski, J. *QuantEcon* — Monte Carlo methods
- Cox, J., Ross, S., & Rubinstein, M. (1979). Option pricing: A simplified approach. *Journal of Financial Economics*

---

## Repository layout

```
Quant-portfolio/
├── README.md                 # this file — index + full module summaries
├── black-scholes/
│   ├── python/
│   │   ├── analytical.py     # Closed-form B-S + Greeks
│   │   ├── binomial.py       # CRR binomial tree
│   │   ├── trinomial.py      # Trinomial tree
│   │   └── montecarlo.py     # Monte Carlo (plain + antithetic) + MC Greeks
│   ├── anaysis.ipynb         # Convergence analysis notebook
│   └── README.md             # Module-level README
└── …                         # future modules as new top-level directories
```

When new modules are added, extend the **Modules** table above and append a new major section with the same depth.
