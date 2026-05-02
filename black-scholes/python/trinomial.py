import numpy as np
from numba import njit
"""
    Variables

    sigma : volatility (standard deviation)
    tau : time difference between option purchase date and expiration (years)
    S : Price of the option at the time of purchase
    K : strike price (exercise price)
    r : annualized risk free interest (force of interest)

"""


def trinomial_call_price(
    sigma: float, tau: float, S: float, K: float, r: float, n: int, put: bool = False
) -> float:
    dt = tau / n
    up = np.exp(sigma * np.sqrt(2 * dt))
    down = 1 / up

    s = sigma * np.sqrt(dt / 2)
    denom = np.exp(s) - np.exp(-s)
    p_u = ((np.exp(r * dt / 2) - np.exp(-s)) / denom) ** 2
    p_d = ((np.exp(s) - np.exp(r * dt / 2)) / denom) ** 2
    p_m = 1 - p_u - p_d

    down_p = np.array([(x if x >= 0 else 0) for x in range(-n, n + 1)])
    up_p = np.array([(x if x >= 0 else 0) for x in range(n, -n - 1, -1)])

    arr = S * up**up_p * down**down_p

    arr = np.maximum(arr - K, 0) if not put else np.maximum(K - arr, 0)

    for _ in range(n):
        arr = (p_u * arr[:-2] + p_m * arr[1:-1] + p_d * arr[2:]) * np.exp(-r * dt)

    return round(arr[0], 2)


def trinomial_put_price(
    sigma: float, tau: float, S: float, K: float, r: float, n: int
) -> float:
    return trinomial_call_price(sigma, tau, S, K, r, n, True)



@njit
def trinomial_call_price_njit(
    sigma: float, tau: float, S: float, K: float, r: float, n: int, put: bool = False
) -> float:
    dt = tau / n
    up = np.exp(sigma * np.sqrt(2 * dt))
    down = 1 / up

    s = sigma * np.sqrt(dt / 2)
    denom = np.exp(s) - np.exp(-s)
    p_u = ((np.exp(r * dt / 2) - np.exp(-s)) / denom) ** 2
    p_d = ((np.exp(s) - np.exp(r * dt / 2)) / denom) ** 2
    p_m = 1 - p_u - p_d

    up_p   = np.clip(np.arange(n, -n-1, -1), 0, None)
    down_p = np.clip(np.arange(-n, n+1),     0, None)

    arr = S * up**up_p * down**down_p

    arr = np.maximum(arr - K, 0) if not put else np.maximum(K - arr, 0)

    rmdt = np.exp(-r * dt)
    for _ in range(n):
        arr = (p_u * arr[:-2] + p_m * arr[1:-1] + p_d * arr[2:]) * rmdt

    return arr[0]


def trinomial_put_price_njit(
    sigma: float, tau: float, S: float, K: float, r: float, n: int
) -> float:
    return trinomial_call_price_njit(sigma, tau, S, K, r, n, True)