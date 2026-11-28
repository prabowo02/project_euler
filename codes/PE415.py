# Non-titanic sets are, empty set, one point, and >= 3 collinear points 
# Collinear points count, fix two end points, and:
# 2 sum_dx sum_dy (n - dx)(n - dy) (2^{gcd(dx, dy) - 1} - 1)

# = 2 sum_g sum_{a, b <= N/g} (n - ga)(n - gb) (2^{g-1} - 1)

# sum_{a, b} (n - ga)(n - gb) = n^2 sum 1 - ng sum(a + b) + g^2 sum(ab)
# sum(1) = 2 Phi_0(N/g)
# sum(a+b) = 3 Phi_1(N/g)
# sum(ab) = Phi_2(N/g)
# where Phi_m(N) = sum_k^N k^m phi(k)

# So collinear counts is:
# 2 sum_g (2^{g-1} - 1)( 2n^2 Phi_0(N/g) - 3ng Phi_1(N/g) + g^2 Phi_2(N/g) )

# All needed Phi can be found using hyperbola method

from itertools import accumulate
from math import isqrt

MOD = 10**8


# Returns sum_i^x i^k
def power_sum(k, x):
  if k == 0:
    return x
  if k == 1:
    return x * (x + 1) // 2
  if k == 2:
    return x * (x + 1) * (2 * x + 1) // 6
  return (x * (x + 1) // 2) ** 2

# Returns (phi, prefix); prefix[k][m] = Phi_k(m)
def sieve_tables(limit):
  is_prime = [True] * (limit + 1)
  is_prime[0] = is_prime[1] = False
  for p in range(2, isqrt(limit) + 1):
    if is_prime[p]:
      is_prime[p * p :: p] = [False] * len(range(p * p, limit + 1, p))
  primes = [p for p in range(limit + 1) if is_prime[p]]
  del is_prime

  # phi(m) = m * prod(1 - 1/p): apply x -> x - x // p to the multiples of p.
  phi = list(range(limit + 1))
  for p in primes:
    phi[p::p] = [x - x // p for x in phi[p::p]]
  del primes

  prefix = []
  for k in range(3):
    terms = [m**k * phi[m] % MOD for m in range(limit + 1)]
    prefix.append([s % MOD for s in accumulate(terms)])
  return phi, prefix


# Returns big[k][i] = Phi_k(n/i) mod MOD for 1 <= i <= n/limit.
# Uses  Phi_k(M) = sum_{m<=M} m^(k+1) - sum_{d=2..M} d^k * Phi_k(M/d).
def large_values(n_max, limit, phi, prefix):
  count = n_max // limit
  big = [[0] * (count + 1) for _ in range(3)]

  for i in range(count, 0, -1):
    big_m = n_max // i
    r = isqrt(big_m)
    cut = big_m // (r + 1)

    last_big = min(cut, count // i)
    d_big = range(2, last_big + 1)
    d_small = range(max(2, last_big + 1), cut + 1)

    for k in range(3):
      total = power_sum(k + 1, big_m)
      total -= sum([d**k * big[k][i * d] for d in d_big])
      total -= sum([d**k * prefix[k][big_m // d] for d in d_small])
      total -= sum([q**k * phi[q] * power_sum(k, big_m // q) for q in range(1, r + 1)])
      total += prefix[k][r] * power_sum(k, cut)
      big[k][i] = total % MOD
  return big


def T(n_max):
  n = n_max + 1
  limit = min(round(n_max**(2/3)), n_max)
  phi, small = sieve_tables(limit)
  big = large_values(n_max, limit, phi, small)

  # sum g^j * (2^(g-1) - 1) for j = 0, 1, 2
  def weight_prefix(x):
    p = pow(2, x, MOD)
    w0 = p - 1 - x
    w1 = (x - 1) * p + 1 - power_sum(1, x)
    w2 = (x * x - 2 * x + 3) * p - 3 - power_sum(2, x)
    return w0 % MOD, w1 % MOD, w2 % MOD

  collinear = 0
  prev = [0, 0, 0]
  lo = 1
  while lo <= n_max:
    m = n_max // lo
    hi = n_max // m
    if m <= limit:
      f0, f1, f2 = [small[k][m] for k in range(3)]
    else:
      f0, f1, f2 = [big[k][hi] for k in range(3)]
    cur = weight_prefix(hi)
    w0, w1, w2 = cur[0] - prev[0], cur[1] - prev[1], cur[2] - prev[2]
    collinear += 2*n*n*f0*w0 - 3*n*f1*w1 + f2*w2
    collinear %= MOD
    prev = cur
    lo = hi + 1

  return (pow(2, n * n, MOD) - 1 - n * n - 2 * collinear) % MOD


if __name__ == "__main__":
  print(T(1))
  print(T(2))
  print(T(4))
  print(T(111))
  print(T(10**5))
  print(T(10**11))
