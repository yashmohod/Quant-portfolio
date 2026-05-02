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

double trinomial_price_simd(double sigma, double tau, double S, double K, double r, int n, bool put = false) {
    
    double dt = tau / n;
    double up = std::exp(sigma * std::sqrt(dt*2));
    double down = 1.0 / up;

    double s = sigma * std::sqrt(dt/2.0);
    double denom = std::exp(s) - std::exp(-s);
    double p_u = std::pow((std::exp(r*dt/2.0)-std::exp(-s))/denom,2);
    double p_d = std::pow((std::exp(s)-std::exp(r*dt/2.0))/denom,2);
    double p_m = 1.0 - p_u - p_d;

    
    std::vector<double> arr(2*n + 1);
    for (int x = -n; x <= n; x++) {
        double stock = S * std::pow(up, (x>=0? x:0) ) * std::pow(down, (x<=0?-x:0));
        double payoff = put ? K - stock : stock - K;
        arr[x+n] = std::max(payoff, 0.0);
    }    
  

    double rmdt = std::exp(-r * dt);
    __m256d rmdt_v = _mm256_set1_pd(std::exp(-r * dt)); 
    __m256d p_uv = _mm256_set1_pd(p_u); 
    __m256d p_dv = _mm256_set1_pd(p_d); 
    __m256d p_mv = _mm256_set1_pd(p_m); 
    __m256d a;
    __m256d b;
    __m256d c;

    for(int z = 0; z < n; z++) {
        int idx = 2*(n - z);

        for (int x = 0; x < idx-3; x+=4) {
            a = _mm256_loadu_pd(&arr[x]);
            b = _mm256_loadu_pd(&arr[x+1]);
            c = _mm256_loadu_pd(&arr[x+2]);

            a = _mm256_mul_pd(a,p_uv);
            b = _mm256_mul_pd(b,p_mv);
            c = _mm256_mul_pd(c,p_dv);
            
            b = _mm256_add_pd(b,c);
            a = _mm256_add_pd(a,b);
            a = _mm256_mul_pd(a,rmdt_v);
            
            _mm256_storeu_pd(&arr[x],a);
        }
        int simd_end = (idx / 4) * 4;
        for (int x = simd_end; x < idx; x++) {
            arr[x] = ( p_u * arr[x-1] + p_m * arr[x] + p_d * arr[x + 1]) * rmdt;
        }

    }

    return arr[0];
}

double trinomial_price(double sigma, double tau, double S, double K, double r, int n, bool put = false) {
    double dt = tau / n;
    double up = std::exp(sigma * std::sqrt(dt*2));
    double down = 1.0 / up;

    double s = sigma * std::sqrt(dt/2.0);
    double denom = std::exp(s) - std::exp(-s);
    double p_u = std::pow((std::exp(r*dt/2.0)-std::exp(-s))/denom,2);
    double p_d = std::pow((std::exp(s)-std::exp(r*dt/2.0))/denom,2);
    double p_m = 1.0 - p_u - p_d;

    
    std::vector<double> arr(2*n + 1);
    for (int x = -n; x <= n; x++) {
        double stock = S * std::pow(up, (x>=0? x:0) ) * std::pow(down, (x<=0?-x:0));
        double payoff = put ? K - stock : stock - K;
        arr[x+n] = std::max(payoff, 0.0);
    }

    double rmdt = std::exp(-r * dt);
    for (int z = 0; z < n; z++) {
        for (int x = 1; x < 2*(n - z)-1; x++) {
            arr[x] = ( p_u * arr[x] + p_m * arr[x+1] + p_d * arr[x + 2]) * rmdt;
        }
    }

    return arr[0];
}

double trinomial_call_price(double sigma, double tau, double S, double K, double r, int n,bool simd_enable) {
    if(simd_enable){
        return trinomial_price_simd(sigma, tau, S, K, r, n, false);
    }
    else{
        return trinomial_price(sigma, tau, S, K, r, n, false);
    }
}

double trinomial_put_price(double sigma, double tau, double S, double K, double r, int n, bool simd_enable) {
    if(simd_enable){
        return trinomial_price_simd(sigma, tau, S, K, r, n, true);
    }
    else{
        return trinomial_price(sigma, tau, S, K, r, n, true);
    }
}


#include <pybind11/pybind11.h>
namespace py = pybind11;

PYBIND11_MODULE(trinomial_cpp, m) {
    m.def("trinomial_call_price", &trinomial_call_price);
    m.def("trinomial_put_price",  &trinomial_put_price);
}
