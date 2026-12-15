# 统计一行文字里出现次数最多的前 k 个字母
# 并列的字母也要全部输出

k = int(input())
line = input()

counts = {}
for ch in line:
    if "a" <= ch <= "z" or "A" <= ch <= "Z":
        upper = ch.upper()
        if upper in counts:
            counts[upper] += 1
        else:
            counts[upper] = 1

# 按 (出现次数, 字母) 从大到小排，第 k 名的次数就是门槛
ranked = sorted([(counts[letter], letter) for letter in counts], reverse=True)
cutoff = ranked[min(k, len(ranked)) - 1][0]

result = []
for letter in counts:
    if counts[letter] >= cutoff:
        result.append(letter)
result.sort()
print("".join(result))
