# 求所有边长为整数、周长为 n 的原始直角三角形
# 用公式生成：a = m^2 - k^2, b = 2*m*k, c = m^2 + k^2
# 要求 m > k > 0, gcd(m, k) = 1, m 和 k 一奇一偶，此时周长 = 2*m*(m+k)

def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a

n = int(input())
triangles = []

limit = int((n // 2) ** 0.5) + 2
for m in range(2, limit):
    for k in range(1, m):
        if 2 * m * (m + k) == n and gcd(m, k) == 1 and (m - k) % 2 == 1:
            x = m * m - k * k
            y = 2 * m * k
            triangles.append((min(x, y), max(x, y), m * m + k * k))

triangles.sort()
print(len(triangles))
for a, b, c in triangles:
    print(a, b, c)
