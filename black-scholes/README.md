# Options Pricing — Four Methods

European options pricing implemented from scratch in Python using four independent methods. All methods converge to the same fair price, validated against the closed-form Black-Scholes solution with put-call parity checks, standard error analysis, and Greeks comparison.

## Methods

| Method | File | Status |
|--------|------|--------|
| Closed-form Black-Scholes | `python/analytical.py` | Done |
| Cox-Ross-Rubinstein Binomial Tree | `python/binomial.py` | Done |
| Trinomial Tree | `python/trinomial.py` | Done |
| Monte Carlo (plain + antithetic) | `python/montecarlo.py` | Done |

### Closed-Form (Analytical)

Direct evaluation of the Black-Scholes formula using standard $d_1$/$d_2$ notation (Hull convention):

$$d_1 = \frac{1}{\sigma\sqrt{\tau}} \left[ \ln\frac{S}{K} + \left(r + \frac{\sigma^2}{2}\right)\tau \right], \qquad d_2 = d_1 - \sigma\sqrt{\tau}$$

$$C = S\,\Phi(d_1) - K e^{-r\tau}\,\Phi(d_2), \qquad P = K e^{-r\tau}\,\Phi(-d_2) - S\,\Phi(-d_1)$$

Also provides closed-form Greeks: Delta, Gamma, Vega, Theta, Rho.

### Binomial Tree

CRR lattice with risk-neutral probability $p = (e^{r\Delta t} - d) / (u - d)$, where $u = e^{\sigma\sqrt{\Delta t}}$ and $d = 1/u$. Backward induction from terminal payoffs discounted at the risk-free rate.

### Trinomial Tree

Three-branch lattice with jump size $u = e^{\sigma\sqrt{2\Delta t}}$. Probabilities $p_u$, $p_m$, $p_d$ are derived from moment-matching conditions following the Kamrad-Ritchken parameterization. Converges faster than binomial for the same number of time steps.

### Monte Carlo

Geometric Brownian Motion simulation using the exact terminal price formula:

$$S_\tau = S \cdot \exp\!\left[\left(r - \frac{\sigma^2}{2}\right)\tau + \sigma\sqrt{\tau}\,Z\right], \qquad Z \sim \mathcal{N}(0,1)$$

Features:
- **Antithetic variates** for variance reduction — uses paired paths (+Z, -Z) to reduce standard error by ~30%
- **Standard error and 95% confidence intervals** returned with every price estimate
- **Greeks via finite differences** with common random numbers (same seed for bumped runs to eliminate MC noise from the derivative estimate)

## Results

Default parameters: S=100, K=100, r=5%, sigma=20%, tau=1 year.

### Pricing and put-call parity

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

### Greeks comparison

```
Greek        Analytical           MC      MC Anti
--------------------------------------------------
Delta          0.636831     0.635929     0.636727
Gamma          0.018762     0.018696     0.018824
Vega          37.524035    37.450364    37.559801
Theta         -6.414028    -6.403523    -6.417580
Rho           53.232482    53.167510    53.229803
```

MC Greeks are computed via central finite differences. Common random numbers ensure the price difference isolates the parameter sensitivity rather than MC noise.

### Convergence

The analysis notebook (`anaysis.ipynb`) plots all five pricing methods on a single log-scale chart. Trees converge within ~200 steps; MC tightens progressively from 10^2 to 10^6 paths. A separate subplot compares standard error decay for plain MC vs. antithetic, both showing the expected 1/sqrt(n) rate with antithetic consistently lower.

## Project Structure

```
black-scholes/
├── python/
│   ├── analytical.py      # Closed-form Black-Scholes + Greeks
│   ├── binomial.py        # CRR binomial tree
│   ├── trinomial.py       # Trinomial tree
│   └── montecarlo.py      # Monte Carlo (plain + antithetic) + MC Greeks
├── anaysis.ipynb          # Convergence analysis notebook
└── README.md
```

## Connection to Research

The Black-Scholes PDE is mathematically equivalent to the heat equation — the same PDE studied in my co-authored paper on thermal diffusion in metal rods (*American Journal of Physics*, Vol. 93, Sep 2025, [DOI: 10.1119/5.0269525](https://doi.org/10.1119/5.0269525)). The finite-difference techniques used there (Crank-Nicolson, stability analysis) map directly onto lattice methods for derivative pricing. The MC Greeks in this project use the same central-difference stencil applied to a stochastic estimator rather than a PDE grid. This module makes the physics-to-finance bridge concrete.

## Roadmap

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

## Dependencies

- NumPy
- SciPy
- Matplotlib (notebook only)

## References

- Hull, J.C. *Options, Futures, and Other Derivatives*
- Sargent, T. & Stachurski, J. *QuantEcon* — Monte Carlo Methods
- Cox, J., Ross, S., & Rubinstein, M. (1979). Option pricing: A simplified approach. *Journal of Financial Economics*
