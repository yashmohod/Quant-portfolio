import numpy as np
from numpy.random import randn
from numba import njit

"""
    Variables

    sigma : volatility (standard deviation)
    tau : time difference between option purchase date and expiration (years)
    S : Price of the option at the time of purchase
    K : strike price (exercise price)
    r : annualized risk free interest (force of interest)

"""


def monte_carlo_call_price(
    sigma: float,
    tau: float,
    S: float,
    K: float,
    r: float,
    n: int,
    put: bool = False,
    antithetic: bool = False,
) -> float:

    if antithetic:
        Z = randn(n // 2)
        stp = S * np.exp((r - (sigma**2) / 2) * tau + sigma * np.sqrt(tau) * Z)
        stm = S * np.exp((r - (sigma**2) / 2) * tau + sigma * np.sqrt(tau) * -Z)
        payoff = (
            (np.maximum(stp - K, 0) + np.maximum(stm - K, 0)) / 2
            if not put
            else (np.maximum(K - stp, 0) + np.maximum(K - stm, 0)) / 2
        )
    else:
        Z = randn(n)
        st = S * np.exp((r - (sigma**2) / 2) * tau + sigma * np.sqrt(tau) * Z)
        payoff = np.maximum(st - K, 0) if not put else np.maximum(K - st, 0)

    Y = np.exp(-r * tau) * payoff  # discounted payoff
    price = np.mean(Y)
    se = np.std(Y, ddof=1) / np.sqrt(len(Y))
    ci_lower = price - 1.96 * se
    ci_upper = price + 1.96 * se

    return price, se, ci_lower, ci_upper


def monte_carlo_put_price(
    sigma: float,
    tau: float,
    S: float,
    K: float,
    r: float,
    n: int,
    antithetic: bool = False,
) -> float:
    return monte_carlo_call_price(sigma, tau, S, K, r, n, True, antithetic)


# only for bench mark
@njit
def monte_carlo_call_price_njit(
    sigma: float,
    tau: float,
    S: float,
    K: float,
    r: float,
    n: int,
    put: bool = False,
    antithetic: bool = False,
) -> float:
    Z = np.random.randn(n)
    st = S * np.exp((r - sigma * sigma / 2) * tau + sigma * np.sqrt(tau) * Z)
    payoff = np.maximum(st - K, 0)
    return np.mean(payoff) * np.exp(-r * tau)


def monte_carlo_put_price_njit(
    sigma: float,
    tau: float,
    S: float,
    K: float,
    r: float,
    n: int,
    antithetic: bool = False,
) -> float:
    return monte_carlo_call_price_njit(sigma, tau, S, K, r, n, True, antithetic)


def mc_greek(
    sigma: float,
    tau: float,
    S: float,
    K: float,
    r: float,
    n: int,
    param: str,
    h: float,
    seed: int = 42,
    antithetic: bool = False,
) -> float:

    if param == "gamma":
        args_up = {
            "sigma": sigma,
            "tau": tau,
            "S": S,
            "K": K,
            "r": r,
            "n": n,
            "antithetic": antithetic,
        }
        args_down = {
            "sigma": sigma,
            "tau": tau,
            "S": S,
            "K": K,
            "r": r,
            "n": n,
            "antithetic": antithetic,
        }
        args_ = {
            "sigma": sigma,
            "tau": tau,
            "S": S,
            "K": K,
            "r": r,
            "n": n,
            "antithetic": antithetic,
        }
        args_up["S"] += h
        args_down["S"] -= h

        np.random.seed(seed)
        price_up = monte_carlo_call_price(**args_up)[0]

        np.random.seed(seed)
        price_mid = monte_carlo_call_price(**args_)[0]

        np.random.seed(seed)
        price_down = monte_carlo_call_price(**args_down)[0]

        return (price_up - 2 * price_mid + price_down) / h**2

    else:
        args_up = {
            "sigma": sigma,
            "tau": tau,
            "S": S,
            "K": K,
            "r": r,
            "n": n,
            "antithetic": antithetic,
        }
        args_down = {
            "sigma": sigma,
            "tau": tau,
            "S": S,
            "K": K,
            "r": r,
            "n": n,
            "antithetic": antithetic,
        }
        args_up[param] += h
        args_down[param] -= h

        np.random.seed(seed)
        price_up = monte_carlo_call_price(**args_up)[0]

        np.random.seed(seed)
        price_down = monte_carlo_call_price(**args_down)[0]

        if param == "tau":
            return -(price_up - price_down) / (2 * h)
        else:
            return (price_up - price_down) / (2 * h)
