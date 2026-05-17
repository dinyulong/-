# ──────────────────────────────
#  Python 学习 03：if 判断
# ──────────────────────────────

# 生活里经常需要做决定：如果下雨 → 带伞，如果晴天 → 出门
# if 就是帮程序做决定的东西

# ─── 1. 最简单的 if ───
# 格式：if 条件:
#          做的事（注意前面空 4 格！）

weather = "下雨"

if weather == "下雨":
    print("记得带伞！")
print()

# ─── 2. 比较：== 和 = ───
# =   赋值，把右边装进左边盒子
# ==  比较，看两边是否相等

x = 10
print(x == 10)  # True
print(x == 5)   # False
print()

# ─── 3. if-else：二选一 ───

score = 55

if score >= 60:
    print("及格！")
else:
    print("不及格，继续加油")
print()

# ─── 4. if-elif-else：多选一 ───

score = 85

if score >= 90:
    grade = "优秀"
elif score >= 80:
    grade = "良好"
elif score >= 60:
    grade = "及格"
else:
    grade = "不及格"

print(f"{score} 分 → {grade}")
print()

# ─── 5. 比较运算符 ───

a = 10
b = 20
print(f"a={a}, b={b}")
print(f"a==b ? {a == b}")
print(f"a!=b ? {a != b}")
print(f"a<b  ? {a < b}")
print(f"a>b  ? {a > b}")
print()

# ─── 6. and 和 or ───

age = 25
has_ticket = True

if age >= 18 and has_ticket:
    print("可以入场看电影")
else:
    print("不能入场")
print()
