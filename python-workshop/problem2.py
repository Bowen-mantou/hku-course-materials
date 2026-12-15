# 用 Luhn 算法批量检查信用卡号

def luhn_ok(digits):
    # 把数字串反过来，从右往左看：第 2、4、6... 位翻倍
    digits = digits[::-1]
    total = 0
    for i in range(len(digits)):
        d = int(digits[i])
        if i % 2 == 1:
            d = d * 2
            if d > 9:
                d = d - 9
        total += d
    return total % 10 == 0

t = int(input())
for i in range(1, t + 1):
    card = input()
    # 先去掉空格和横杠，再数长度
    digits = card.replace(" ", "").replace("-", "")
    ok = len(digits) == 16 and digits.isdigit() and luhn_ok(digits)
    if ok:
        print("Card " + str(i) + ": valid")
    else:
        print("Card " + str(i) + ": invalid")
