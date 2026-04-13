# Options Pricing — Four Methods

> **Status: Work in Progress** — Monte Carlo simulation is under active development.

European options pricing implemented from scratch in Python using four independent methods. All methods converge to the same fair price, validating correctness against the closed-form Black-Scholes solution.

## Methods

| Method | File | Status |
|---|---|---|
| Closed-form Black-Scholes | `python/analytical.py` | Done |
| Cox-Ross-Rubinstein Binomial Tree | `python/binomial.py` | Done |
| Trinomial Tree | `python/trinomial.py` | Done |
| Monte Carlo (GBM paths) | `python/montecarlo.py` | In progress |

### Closed-Form (Analytical)

Direct evaluation of the Black-Scholes formula using standard \(d_1\)/\(d_2\) notation (Hull convention):

$$d_1 = \frac{1}{\sigma\sqrt{\tau}} \left[ \ln\frac{S}{K} + \left(r + \frac{\sigma^2}{2}\right)\tau \right], \qquad d_2 = d_1 - \sigma\sqrt{\tau}$$

$$C = S\,\Phi(d_1) - K e^{-r\tau}\,\Phi(d_2), \qquad P = K e^{-r\tau}\,\Phi(-d_2) - S\,\Phi(-d_1)$$

### Binomial Tree

CRR lattice with risk-neutral probability \(p = (e^{r\,\Delta t} - d) / (u - d)\), where \(u = e^{\sigma\sqrt{\Delta t}}\) and \(d = 1/u\). Backward induction from terminal payoffs discounted at the risk-free rate. Includes a bounds check on \(p\) to catch degenerate inputs.

### Trinomial Tree

Three-branch lattice with jump size \(u = e^{\sigma\sqrt{2\,\Delta t}}\). Probabilities \(p_u\), \(p_m\), \(p_d\) are derived from moment-matching conditions following the Kamrad-Ritchken parameterization. Converges faster than binomial for the same number of time steps.

### Monte Carlo (WIP)

Geometric Brownian Motion path simulation. Planned features:
- Antithetic variates for variance reduction
- Convergence plot (price vs. number of paths on log scale)
- Comparison of standard vs. antithetic variance

## Results

With default parameters (S=100, K=100, r=5%, σ=20%, τ=1yr):

```
           Implementation       Call        Put
--------------------------------------------------
           Analytical           10.45       5.57
           Binomial             10.45       5.57
           Trinomial            10.45       5.57
```

The convergence notebook (`anaysis.ipynb`) plots binomial and trinomial prices against the analytical solution as the number of time steps increases, showing both methods converging from opposite sides.

## Project Structure

```
black-scholes/
├── python/
│   ├── analytical.py      # Closed-form Black-Scholes
│   ├── binomial.py        # CRR binomial tree
│   ├── trinomial.py       # Trinomial tree
│   └── montecarlo.py      # Monte Carlo (WIP)
├── anaysis.ipynb          # Convergence analysis notebook
└── README.md
```

## Connection to Research

The Black-Scholes PDE is mathematically equivalent to the heat equation — the same PDE studied in my co-authored paper on thermal diffusion in metal rods (*American Journal of Physics*, Vol. 93, Sep 2025, [DOI: 10.1119/5.0269525](https://doi.org/10.1119/5.0269525)). The finite-difference techniques used there (Crank-Nicolson, stability analysis) map directly onto lattice methods for derivative pricing. This project makes that connection concrete by implementing the financial side.

## Roadmap

- [x] Closed-form Black-Scholes
- [x] Binomial tree with convergence plot
- [x] Trinomial tree with convergence plot
- [ ] Monte Carlo with antithetic variates
- [ ] All four methods on one convergence chart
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
