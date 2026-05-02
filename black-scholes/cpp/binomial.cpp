#include <iostream>
#include <vector>
#include <cmath>
#include <iomanip>
#include <stdexcept>
#include <immintrin.h>  
/*

  Variables

  sigma : volatility (standard deviation)
  tau   : time difference between option purchase date and expiration (years)
  S     : price of the option at the time of purchase
  K     : strike price (exercise price)
  r     : annualized risk free interest (force of interest)

 */

double binomial_price_simd(double sigma, double tau, double S, double K, double r, int n, bool put = false) {
    double dt = tau / n;
    double up = std::exp(sigma * std::sqrt(dt));
    double down = 1.0 / up;
    double p = (std::exp(r * dt) - down) / (up - down);


    if (p <= 0.0 || p >= 1.0)
        throw std::invalid_argument("Risk-neutral probability out of bounds — increase n or check inputs");

    std::vector<double> arr(n + 1);
    for (int x = 0; x <= n; x++) {
        double stock = S * std::pow(up, x) * std::pow(down, n - x);
        double payoff = put ? K - stock : stock - K;
        arr[x] = std::max(payoff, 0.0);
    }


    double rmdt = std::exp(-r * dt);
    __m256d rmdt_v = _mm256_set1_pd(std::exp(-r * dt)); 
    __m256d p_v = _mm256_set1_pd(p); 
    __m256d ps_v = _mm256_set1_pd((1-p)); 
    __m256d a;
    __m256d b;

    for (int z = 0; z < n; z++) {
        int idx = n-z;

        for (int x = 0; x < idx-3; x+=4) {
            a = _mm256_loadu_pd(&arr[x]);
            b = _mm256_loadu_pd(&arr[x+1]);
            a = _mm256_fmadd_pd(b, p_v, _mm256_mul_pd(a, ps_v));  // a*ps + b*p in one shot
            a = _mm256_mul_pd(a, rmdt_v);
            _mm256_storeu_pd(&arr[x], a);
        }
        int simd_end = (idx / 4) * 4;
        for (int x = simd_end; x < idx; x++) {
            arr[x] = (p * arr[x + 1] + (1 - p) * arr[x]) * rmdt;
        }

    }

    return arr[0];
}

double binomial_price(double sigma, double tau, double S, double K, double r, int n, bool put = false) {
    double dt = tau / n;
    double up = std::exp(sigma * std::sqrt(dt));
    double down = 1.0 / up;
    double p = (std::exp(r * dt) - down) / (up - down);

    if (p <= 0.0 || p >= 1.0)
        throw std::invalid_argument("Risk-neutral probability out of bounds — increase n or check inputs");

    std::vector<double> arr(n + 1);
    for (int x = 0; x <= n; x++) {
        double stock = S * std::pow(up, x) * std::pow(down, n - x);
        double payoff = put ? K - stock : stock - K;
        arr[x] = std::max(payoff, 0.0);
    }

    double rmdt = std::exp(-r * dt);
    for (int z = 0; z < n; z++) {
        for (int x = 0; x < n - z; x++) {
            arr[x] = (p * arr[x + 1] + (1 - p) * arr[x]) * rmdt;
        }
    }

    return arr[0];
}

double binomial_call_price(double sigma, double tau, double S, double K, double r, int n,bool simd_enable) {
    if(simd_enable){
        return binomial_price_simd(sigma, tau, S, K, r, n, false);
    }
    else{
        return binomial_price(sigma, tau, S, K, r, n, false);
    }
}

double binomial_put_price(double sigma, double tau, double S, double K, double r, int n, bool simd_enable) {
    if(simd_enable){
        return binomial_price_simd(sigma, tau, S, K, r, n, true);
    }
    else{
        return binomial_price(sigma, tau, S, K, r, n, true);
    }
}


#include <pybind11/pybind11.h>
namespace py = pybind11;

PYBIND11_MODULE(binomial_cpp, m) {
    m.def("binomial_call_price", &binomial_call_price);
    m.def("binomial_put_price",  &binomial_put_price);
}
