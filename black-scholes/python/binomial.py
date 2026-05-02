import numpy as np
from scipy.stats import norm
from numba import njit
'''
    Variables

    sigma : volatility (standard deviation)
    tau : time difference between option purchase date and expiration (years)
    S : Price of the option at the time of purchase
    K : strike price (exercise price)
    r : annualized risk free interest (force of interest)

'''

def binomial_call_price(sigma:float,tau:float,S:float,K:float,r:float,n:int,put:bool = False)->float:
    dt = tau/n 
    up = np.exp(sigma*np.sqrt(dt))
    down = 1/up

    up_p = np.arange(0,n+1,1)
    down_p = np.arange(n,-1,-1)

    arr = S * up**up_p * down**down_p
    
    p = (np.exp(r*dt)-down)/(up-down)
    if not (0 < p < 1):
        raise ValueError("Risk-neutral probability out of bounds — increase n or check inputs")

    arr = np.maximum(arr - K, 0) if not put else np.maximum(K-arr, 0)

    for _ in range(n):
        arr = (p * arr[1:] + (1 - p) * arr[:-1]) * np.exp(-r * dt)
    
    return round(arr[0],2)



def binomial_put_price(sigma:float,tau:float,S:float,K:float,r:float,n:float)->float:
    return binomial_call_price(sigma,tau,S,K,r,n,True)




@njit
def binomial_call_price_njit(sigma: float, tau: float, S: float, K: float, r: float, n: int, put: bool = False) -> float:
    dt = tau / n
    up = np.exp(sigma * np.sqrt(dt))
    down = 1 / up
    p = (np.exp(r * dt) - down) / (up - down)

    up_p = np.arange(0, n + 1, 1)
    down_p = np.arange(n, -1, -1)
    arr = S * up**up_p * down**down_p

    arr = np.maximum(arr - K, 0) if not put else np.maximum(K - arr, 0)

    for _ in range(n):
        arr = (p * arr[1:] + (1 - p) * arr[:-1]) * np.exp(-r * dt)

    return arr[0]



def binomial_put_price_njit(sigma:float,tau:float,S:float,K:float,r:float,n:float)->float:
    return binomial_call_price(sigma,tau,S,K,r,n,True)