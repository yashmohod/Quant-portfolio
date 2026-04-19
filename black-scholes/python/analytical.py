import numpy as np
from scipy.stats import norm
'''
	Variables

	sigma : volatility (standard deviation)
	tau : time difference between option purchase date and expiration (years)
	S : Price of the option at the time of purchase
	K : strike price (exercise price)
	r : annualized risk free interest (force of interest)

'''

def calculate_d1_d2(sigma:float,tau:float,S:float,K:float,r:float)->tuple[float,float]:
	tau_sqrt = np.sqrt(tau)
	d1 = (1/(sigma*tau_sqrt))*(np.log(S/K)+((r+((sigma**2)/2))*tau))
	d2 = d1 - sigma*tau_sqrt
	return d1,d2

def analytical_call_price(sigma:float,tau:float,S:float,K:float,r:float)->float:
	d1,d2 = calculate_d1_d2(sigma,tau,S,K,r)
	return norm.cdf(d1)*S - norm.cdf(d2)*K*np.exp(-r*tau)

def analytical_put_price(sigma:float,tau:float,S:float,K:float,r:float)->float:
	d1,d2 = calculate_d1_d2(sigma,tau,S,K,r)
	return norm.cdf(-d2)*K*np.exp(-r*tau) - norm.cdf(-d1)*S 

def bs_delta(sigma:float,tau:float,S:float,K:float,r:float,put=False)->float:
	d1,_ = calculate_d1_d2(sigma,tau,S,K,r)
	return norm.cdf(d1) if not put else norm.cdf(d1)-1

def bs_gamma(sigma:float,tau:float,S:float,K:float,r:float,put=False)->float:
	d1,_ = calculate_d1_d2(sigma,tau,S,K,r)
	return norm.pdf(d1)/(S * sigma * np.sqrt(tau))

def bs_vega(sigma:float,tau:float,S:float,K:float,r:float,put=False)->float:
	d1,_ = calculate_d1_d2(sigma,tau,S,K,r)
	return S * norm.pdf(d1) * np.sqrt(tau)

def bs_theta(sigma:float,tau:float,S:float,K:float,r:float,put=False)->float:
	d1,d2 = calculate_d1_d2(sigma,tau,S,K,r)
	term1 = -(S * norm.pdf(d1) * sigma) / (2*np.sqrt(tau))
	if not put:
		return term1 - r*K*np.exp(-r*tau)*norm.cdf(d2)
	else:
		return term1 + r*K*np.exp(-r*tau)*norm.cdf(-d2)

def bs_rho(sigma:float,tau:float,S:float,K:float,r:float,put=False)->float:
	_,d2 = calculate_d1_d2(sigma,tau,S,K,r)
	if not put:
		return K*tau*np.exp(-r*tau)*norm.cdf(d2)
	else:
		return -K*tau*np.exp(-r*tau)*norm.cdf(-d2)


