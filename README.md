# Quant-portfolio

A growing collection of **quantitative finance models and experiments**, implemented for learning, validation, and portfolio visibility. The repo is organized as **one top-level folder per model or sub-project**; each module can keep its own `README.md` for local context, while **this file remains the single place that lists every module and mirrors their substance** so newcomers see the full picture without opening multiple files.

**Today:** European options pricing (Black-Scholes family). **Next:** more models and tooling will be added as sibling directories here—same pattern: code + optional module README + summary duplicated below.

---

## Modules

| Module | Path | Focus | Status |
|--------|------|--------|--------|
| Black-Scholes & lattice/MC | [`black-scholes/`](black-scholes/) | Analytical, binomial, trinomial, Monte Carlo (WIP) | Active |
| *(planned)* | — | e.g. Greeks/VaR, other pricers, backtests | — |

---

## Black-Scholes (`black-scholes/`)

> **Status: work in progress** — Monte Carlo simulation is under active development.

European options pricing implemented from scratch in Python using four independent approaches. Completed methods agree with the closed-form Black-Scholes solution; trees are checked against it in a notebook.

### Methods

| Method | File | Status |
|--------|------|--------|
| Closed-form Black-Scholes | `black-scholes/python/analytical.py` | Done |
| Cox-Ross-Rubinstein binomial tree | `black-scholes/python/binomial.py` | Done |
| Trinomial tree | `black-scholes/python/trinomial.py` | Done |
| Monte Carlo (GBM paths) | `black-scholes/python/montecarlo.py` | In progress |

#### Closed-form (analytical)

Standard \(d_1\)/\(d_2\) notation (Hull convention):

$$d_1 = \frac{1}{\sigma\sqrt{\tau}} \left[ \ln\frac{S}{K} + \left(r + \frac{\sigma^2}{2}\right)\tau \right], \qquad d_2 = d_1 - \sigma\sqrt{\tau}$$

$$C = S\,\Phi(d_1) - K e^{-r\tau}\,\Phi(d_2), \qquad P = K e^{-r\tau}\,\Phi(-d_2) - S\,\Phi(-d_1)$$

#### Binomial tree

CRR lattice with risk-neutral probability \(p = (e^{r\,\Delta t} - d) / (u - d)\), where \(u = e^{\sigma\sqrt{\Delta t}}\) and \(d = 1/u\). Backward induction from terminal payoffs discounted at the risk-free rate. Includes a bounds check on \(p\) to catch degenerate inputs.

#### Trinomial tree

Three-branch lattice with jump size \(u = e^{\sigma\sqrt{2\,\Delta t}}\). Probabilities \(p_u\), \(p_m\), \(p_d\) follow moment-matching (Kamrad–Ritchken style). Typically converges faster than binomial for a comparable number of time steps.

#### Monte Carlo (WIP)

Geometric Brownian motion paths. Planned: antithetic variates, convergence vs. number of paths (log scale), and variance comparison vs. plain Monte Carlo.

### Sample results

Default parameters: \(S=100\), \(K=100\), \(r=5\%\), \(\sigma=20\%\), \(\tau=1\) year.

```
           Implementation       Call        Put
--------------------------------------------------
           Analytical           10.45       5.57
           Binomial             10.45       5.57
           Trinomial            10.45       5.57
```

The notebook [`black-scholes/anaysis.ipynb`](black-scholes/anaysis.ipynb) plots binomial and trinomial prices against the analytical solution as the number of time steps grows.

### Layout (Black-Scholes)

```
black-scholes/
├── python/
│   ├── analytical.py
│   ├── binomial.py
│   ├── trinomial.py
│   └── montecarlo.py
├── anaysis.ipynb
└── README.md
```

### Research note

The Black-Scholes PDE is the same class of problem as the heat equation—the PDE studied in my co-authored work on thermal diffusion in metal rods (*American Journal of Physics*, Vol. 93, Sep 2025, [DOI: 10.1119/5.0269525](https://doi.org/10.1119/5.0269525)). Finite-difference ideas from that line of work connect naturally to lattice methods for derivatives; this module is the pricing side of that bridge.

### Roadmap (Black-Scholes)

- [x] Closed-form Black-Scholes  
- [x] Binomial tree + convergence plot  
- [x] Trinomial tree + convergence plot  
- [ ] Monte Carlo with antithetic variates  
- [ ] Single chart: all four methods  
- [ ] `pytest` (put–call parity, convergence, boundaries)  
- [ ] C++ rebuild for benchmarking  

### Dependencies (Black-Scholes)

- NumPy  
- SciPy  
- Matplotlib (notebook only)  

### References (Black-Scholes)

- Hull, J.C. *Options, Futures, and Other Derivatives*  
- Sargent, T. & Stachurski, J. *QuantEcon* — Monte Carlo methods  
- Cox, J., Ross, S., & Rubinstein, M. (1979). Option pricing: A simplified approach. *Journal of Financial Economics*  

---

## Repository layout (repo root)

```
Quant-portfolio/
├── README.md                 # this file — index + full module summaries
├── black-scholes/
│   ├── README.md             # Black-Scholes–local notes (optional duplicate)
│   └── ...
└── …                         # future modules as new top-level directories
```

When new modules are added, extend the **Modules** table above and append a new major section with the same depth (purpose, status, math/code pointers, roadmap, deps, references as relevant).
