#include <iostream>
#include <vector>
#include <cmath>
#include <iomanip>
#include <immintrin.h>
#include <pybind11/pybind11.h>
#include <random>
#include <omp.h> 
/*

  Variables

  sigma : volatility (standard deviation)
  tau   : time difference between option purchase date and expiration (years)
  S     : price of the option at the time of purchase
  K     : strike price (exercise price)
  r     : annualized risk free interest (force of interest)

 */

double montecarlo_price_simd(double sigma, double tau, double S, double K, double r, int n, bool put = false) {
  
  int nn = n%4;
  int n_simd = n / 4;

  __m256d K_p_simd = _mm256_set1_pd(K); 
  __m256d K_m_simd = _mm256_set1_pd(-K); 
  __m256d neg_one_simd = _mm256_set1_pd(-1); 
  __m256d zero = _mm256_set1_pd(0.0);
  double sum = 0;
  double p1 = (r - sigma*sigma/2) * tau;
  double sqrt_tau = std::sqrt(tau);
  double discount = std::exp(-r*tau);

  
  #pragma omp parallel reduction(+:sum)
  {
    __m256d sum_simd = _mm256_setzero_pd();
    std::mt19937 rng(std::random_device{}() + omp_get_thread_num());
    std::normal_distribution<double> dist(0.0, 1.0);

    #pragma omp for
    for (int i = 0; i < n_simd; i++) {
        double z_arr[4] = { dist(rng), dist(rng), dist(rng), dist(rng) };
        for(int k = 0; k < 4; k++){
          z_arr[k] = S * std::exp(p1 + sigma * sqrt_tau * z_arr[k]);
        }
        __m256d z = _mm256_loadu_pd(z_arr);
        if(put){
          z = _mm256_mul_pd(neg_one_simd,z);
          z = _mm256_add_pd(K_p_simd,z);
        }else{
          z = _mm256_add_pd(z,K_m_simd);
        }
        z = _mm256_max_pd(z, zero);
        sum_simd =  _mm256_add_pd(sum_simd,z);

    }

    double tmp[4];
    _mm256_storeu_pd(tmp, sum_simd);
    for (int k = 0; k < 4; k++) sum += tmp[k];
  }


  std::random_device rd;
  std::mt19937 gen(rd());
  std::normal_distribution<double> dist_(0.0,1.0);

  for (int x = 0; x < nn; x++) {
    double z = dist_(gen);
    double st = S * std::exp(p1 + sigma * sqrt_tau * z);
    sum += std::max(put ? K - st : st - K, 0.0);
  }

  return (sum/n)*discount;

}

double montecarlo_price(double sigma, double tau, double S, double K, double r, int n, bool put = false) {
  std::random_device rd;
  std::mt19937 gen(rd());
  std::normal_distribution<double> dist(0.0,1.0);
  

  double p1 = (r - std::pow(sigma,2)/2) * tau;
  double sqrt_tau = std::sqrt(tau);
  double discount = std::exp(-r*tau);
  double sum = 0;
  for (int x = 0; x < n; x++) {
    double z = dist(gen);
    double st = S * std::exp(p1 + sigma * sqrt_tau * z);
    sum += std::max(put ? K - st : st - K, 0.0);
  }
  return (sum/n)*discount;
}

double montecarlo_call_price(double sigma, double tau, double S, double K, double r, int n,bool simd_enable) {
  if(simd_enable){
    return montecarlo_price_simd(sigma,tau,S,K,r,n,false);
  }else{
    return montecarlo_price(sigma,tau,S,K,r,n,false);
  }
}

double montecarlo_put_price(double sigma, double tau, double S, double K, double r, int n, bool simd_enable) {
  if(simd_enable){
    return montecarlo_price_simd(sigma,tau,S,K,r,n,true);
  }else{
    return montecarlo_price(sigma,tau,S,K,r,n,true);
  }
}





namespace py = pybind11;
PYBIND11_MODULE(montecarlo_cpp,m){
  m.def("montecarlo_call_price", &montecarlo_call_price);
  m.def("montecarlo_put_price", &montecarlo_put_price);
}
























