# European Options Pricing — Four Methods, Four Execution Tiers

The Black–Scholes PDE for a European option value $V(S,t)$:

$$\frac{\partial V}{\partial t} + \frac{1}{2}\sigma^2 S^2 \frac{\partial^2 V}{\partial S^2} + rS\frac{\partial V}{\partial S} - rV = 0$$

transforms to the **heat equation** under $x = \ln S$:

$$\frac{\partial u}{\partial t} = \frac{\sigma^2}{2}\frac{\partial^2 u}{\partial x^2}$$

This is the same PDE family as thermal diffusion in a rod — the subject of a finite-difference solver I co-authored for the *American Journal of Physics* (Vol. 93, 2025, [DOI: 10.1119/5.0269525](https://doi.org/10.1119/5.0269525)). This project is a direct extension of that work: binomial and trinomial trees are explicit-like walks on the same diffusion lattice; Monte Carlo samples the risk-neutral path law of the same SDE. Same mathematics, different discretization.

This repository prices European calls and puts in **four independent ways**, verifies convergence and put–call parity across all methods, computes Greeks, and benchmarks **four execution tiers**: NumPy, Numba `njit`, scalar C++ (`-O3 -march=native`), and hand-written **AVX2** intrinsics (Monte Carlo additionally uses **OpenMP** for multi-core path parallelism).

---

## Pricing Methods


| Method          | Role                                                                                                                              | File                                           |
| --------------- | --------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| **Analytical**  | Closed-form Black–Scholes; ground truth; Greeks Δ, Γ, ν, Θ, ρ                                                                     | `[python/analytical.py](python/analytical.py)` |
| **Binomial**    | CRR recombining tree; characteristic odd/even oscillation in the error curve                                                      | `[python/binomial.py](python/binomial.py)`     |
| **Trinomial**   | Three branches per node; faster convergence than binomial at same $n$                                                             | `[python/trinomial.py](python/trinomial.py)`   |
| **Monte Carlo** | GBM paths with antithetic variates $(Z, -Z)$; standard error and 95% CI; Greeks via finite differences with common random numbers | `[python/montecarlo.py](python/montecarlo.py)` |


### Formulas

**Analytical (Black–Scholes):**

$$C = S\Phi(d_1) - Ke^{-r\tau}\Phi(d_2), \quad P = Ke^{-r\tau}\Phi(-d_2) - S\Phi(-d_1)$$

$$d_1 = \frac{\ln(S/K) + (r + \sigma^2/2)\tau}{\sigma\sqrt{\tau}}, \quad d_2 = d_1 - \sigma\sqrt{\tau}$$

**Binomial (CRR):** $u = e^{\sigma\sqrt{\Delta t}}$, $d = 1/u$, $p = (e^{r\Delta t} - d)/(u - d)$, backward induction from terminal payoffs over $n+1$ nodes.

**Trinomial (Kamrad–Ritchken):** $u = e^{\sigma\sqrt{2\Delta t}}$, moment-matched probabilities $p_u, p_m, p_d$, backward induction over $2n+1$ nodes.

**Monte Carlo (GBM terminal sampling):**

$$S_\tau = S\exp\left[\left(r - \frac{\sigma^2}{2}\right)\tau + \sigma\sqrt{\tau}Z\right], \quad Z \sim \mathcal{N}(0,1)$$

Antithetic variates pair each draw $Z$ with $-Z$ to reduce variance. Standard error decays as $O(1/\sqrt{n})$.

---

## Convergence

All four methods converge to the same Black–Scholes fair value. The plots below show pricing convergence (left: call, right: put) and standard error decay for plain vs antithetic Monte Carlo.

Price convergence

Standard error decay

Binomial exhibits the expected odd/even oscillation before converging. Trinomial converges more smoothly and faster at the same $n$. MC antithetic reduces standard error by **29.3%** vs plain MC at $10^6$ paths.

---

## Put–Call Parity and Greeks

Default parameters: $S = K = 100$, $r = 5$, $\sigma = 20$, $\tau = 1$ year.  
Put–call parity: $C - P = S - Ke^{-r\tau} \approx 4.8771$.

### Put–Call Parity


| Implementation     | Call  | Put  | C − P      | Parity | SE     | 95% CI                  |
| ------------------ | ----- | ---- | ---------- | ------ | ------ | ----------------------- |
| Analytical         | 10.45 | 5.57 | 4.8771     | ✓      | —      | —                       |
| Binomial           | 10.45 | 5.57 | 4.8800     | ✓      | —      | —                       |
| Trinomial          | 10.45 | 5.57 | 4.8800     | ✓      | —      | —                       |
| Monte Carlo        | 10.42 | 5.57 | 4.8478     | ✗      | 0.0147 | [10.39, 10.45]          |
| MC Antithetic      | 10.46 | 5.58 | 4.8828     | ✓      | 0.0104 | [10.44, 10.48]          |
| **Expected C − P** |       |      | **4.8771** |        |        | SE reduction: **29.3%** |


Plain MC fails parity at $n = 10^6$ paths due to Monte Carlo noise — antithetic variates restore it by cutting variance nearly in half.

### Greeks (Call, Analytical vs MC)


| Greek     | Analytical | MC     | MC Antithetic |
| --------- | ---------- | ------ | ------------- |
| Delta (Δ) | 0.6368     | 0.6359 | 0.6367        |
| Gamma (Γ) | 0.0188     | 0.0187 | 0.0188        |
| Vega (ν)  | 37.524     | 37.450 | 37.560        |
| Theta (Θ) | −6.414     | −6.404 | −6.418        |
| Rho (ρ)   | 53.232     | 53.168 | 53.230        |


MC Greeks computed via central finite differences with common random numbers to isolate sensitivity from simulation noise.

---

## Execution Tiers and Benchmarks

Each method (except analytical) is benchmarked across four execution tiers:

1. **NumPy** — vectorized Python baseline
2. **Numba** (`njit`) — JIT-compiled loops
3. **C++ scalar** — `g++ -O3 -march=native`, bound via pybind11
4. **C++ AVX2** — hand-written `<immintrin.h>` intrinsics

Monte Carlo additionally uses **OpenMP** for multi-core path parallelism.

### Why SIMD on Trees but OpenMP on Monte Carlo

**Trees:** the backward induction outer loop over time levels $z$ is **sequentially dependent** — level $z+1$ requires level $z$ to be complete. The inner spatial loop over nodes (length $O(n-z)$ for binomial, $O(2(n-z))$ for trinomial) is contiguous, memory-friendly, and data-independent — that is where AVX2 applies. Threading the outer loop would violate data dependencies.

**Monte Carlo:** paths are **embarrassingly parallel** — no path depends on any other until the final average. OpenMP distributes paths across cores while AVX2 accelerates the payoff accumulation inner loop. Each thread holds its own `std::mt19937` for thread-safe RNG with zero contention.

### Binomial

Binomial benchmark

C++and C++ AVX2 track closely (~9x over Python each). The compiler's auto-vectorization at `-O3 -march=native` already vectorizes the scalar inner loop — hand-written AVX2 provides marginal additional gain. Numba JIT achieves ~2–3x over Python on trees.

### Trinomial

Trinomial benchmark

Trinomial shows a **clearer SIMD advantage** than binomial because the inner pass carries $2(n-z)$ nodes vs $(n-z)$ for binomial — more contiguous work per AVX2 chunk means the compiler's auto-vectorization is less competitive. C++scalar: ~6–7x over Python. C++ AVX2: ~8x. The wider array is why SIMD matters more here.

### Monte Carlo

Monte Carlo benchmark

**C++ AVX2 + OpenMP: ~10x over NumPy at $10^6$ paths.** Plain NumPy is fast because `numpy.random.randn` on MKL-linked builds batches normal draws in vectorized C — scalar C++cannot beat it without SIMD and threading. Numba helps less on MC than on trees for the same reason: the bottleneck is RNG generation, not arithmetic. The CPU thermal throttling visible in Python and scalar C++ timing curves at large $n$ is absent in the AVX2+OpenMP version, which distributes load across cores.

### Summary


| Method                     | Python → C++ scalar | Python → C++ AVX2 (+OpenMP for MC) |
| -------------------------- | ------------------- | ---------------------------------- |
| Binomial                   | ~9×                 | ~9×                                |
| Trinomial                  | ~6–7×               | ~8×                                |
| Monte Carlo ($10^6$ paths) | ~1×                 | ~10×                               |


---

## Repository Layout

```
black-scholes/
├── python/
│   ├── analytical.py       # closed-form BS + Greeks
│   ├── binomial.py         # binomial tree + njit version
│   ├── trinomial.py        # trinomial tree + njit version
│   └── montecarlo.py       # MC + antithetic variates + Greeks
├── cpp/
│   ├── binomial.cpp        # scalar + AVX2, pybind11 → binomial_cpp
│   ├── trinomial.cpp       # scalar + AVX2, pybind11 → trinomial_cpp
│   └── montecarlo.cpp      # scalar + AVX2 + OpenMP, pybind11 → montecarlo_cpp
├── analysis.ipynb          # compiles .so files, generates all plots
├── results/
│   ├── benchmark_binomial.png
│   ├── benchmark_trinomial.png
│   └── benchmark_montecarlo.png
├── convergence_pricing.png
├── convergence_se.png
└── README.md
```

---

## Setup and Building the C++ Extensions

**Python dependencies:**

```bash
pip install numpy scipy matplotlib numba pybind11
```

**Toolchain:** `g++` with C++17 and OpenMP support (`libgomp`). On Ubuntu: `sudo apt install g++ libgomp1`.

From the `black-scholes/` directory:

```bash
g++ -O3 -march=native -fopenmp -shared -fPIC \
  $(python3 -m pybind11 --includes) cpp/binomial.cpp \
  -o binomial_cpp$(python3-config --extension-suffix)

g++ -O3 -march=native -fopenmp -shared -fPIC \
  $(python3 -m pybind11 --includes) cpp/trinomial.cpp \
  -o trinomial_cpp$(python3-config --extension-suffix)

g++ -O3 -march=native -fopenmp -shared -fPIC \
  $(python3 -m pybind11 --includes) cpp/montecarlo.cpp \
  -o montecarlo_cpp$(python3-config --extension-suffix)
```

The notebook (`analysis.ipynb`) runs these commands automatically via `subprocess` — run it top to bottom on a fresh clone and everything compiles and benchmarks in one shot. You may see benign `_POSIX_C_SOURCE` / `_XOPEN_SOURCE` warnings from Python headers; these do not affect correctness.

For OpenMP thread control, set before launching the notebook:

```bash
export OMP_NUM_THREADS=8
export OMP_WAIT_POLICY=active
```

---

## Connection to the AJP Paper

The AJP article ([DOI: 10.1119/5.0269525](https://doi.org/10.1119/5.0269525)) implements a finite-difference solver for the heat equation $\partial u/\partial t = \alpha\partial^2 u/\partial x^2$ applied to thermal diffusion in a copper rod. Black–Scholes in log-price coordinates is the same PDE up to a change of variables and boundary conditions. Binomial and trinomial trees are explicit finite-difference schemes on that diffusion lattice; Monte Carlo samples the corresponding SDE directly. The numerical instincts from the physics paper — stability, convergence, error analysis — transfer directly. This project is not a detour into finance; it is the same problem with different boundary conditions.

---

## References

- Hull, J. C. *Options, Futures, and Other Derivatives* (10th ed.)
- Cox, J., Ross, S., & Rubinstein, M. (1979). Option pricing: A simplified approach. *Journal of Financial Economics*, 7(3), 229–263.
- Kamrad, B. & Ritchken, P. (1991). Multinomial approximating models for options with k state variables. *Management Science*, 37(12), 1640–1652.
- Sargent, T. & Stachurski, J. *QuantEcon* — Monte Carlo methods for option pricing.
- Co-authored AJP diffusion paper: [DOI: 10.1119/5.0269525](https://doi.org/10.1119/5.0269525)

---

## Coming Next

**Phase C (paused):** CUDA Monte Carlo — path generation and payoff reduction parallelized across GPU warps using cuRAND, with the current CPU ladder as a regression reference. Monte Carlo is the natural CUDA target: paths are embarrassingly parallel, cuRAND eliminates the scalar RNG bottleneck, and thousands of GPU cores replace the handful of CPU cores OpenMP uses here.