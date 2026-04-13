import numpy as np
from numpy.random import randn
from scipy.stats import norm
'''
    Variables

    sigma : volatility (standard deviation)
    tau : time difference between option purchase date and expiration (years)
    S : Price of the option at the time of purchase
    K : strike price (exercise price)
    r : annualized risk free interest (force of interest)

'''

def monte_carlo_call_price(sigma:float,tau:float,S:float,K:float,r:float,n:int,put:bool = False)->float:
    pass

def monte_carlo_put_price(sigma:float,tau:float,S:float,K:float,r:float,n:float)->float:
    return monte_carlo_call_price(sigma,tau,S,K,r,n,True)

