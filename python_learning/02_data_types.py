# ──────────────────────────────
#  Python 学习 02：数据类型
# ──────────────────────────────

# 回顾：变量 = 盒子，用来存东西
name = "小明"   # name 这个盒子，存了 "小明"

# ─── 1. 字符串 str ───
# 盒子装文字
name = "小明"
city = '上海'     # 单引号双引号都可以
intro = "我叫" + name + "，来自" + city   # + 把字符串拼起来
print(intro)

# 还有一种更方便的拼接方式 f-string
print(f"我叫{name}，来自{city}")
print()

# ─── 2. 整数 int ───
# 盒子装整数
age = 20
year = 2026
birth_year = year - age   # 可以做加减
print(f"{name}今年{age}岁，出生于{birth_year}年")
print()

# ─── 3. 浮点数 float ───
# 盒子装小数
height = 1.75
weight = 68.5
bmi = weight / (height * height)   # BMI 公式
print(f"{name}身高{height}m，体重{weight}kg，BMI = {bmi:.1f}")
print()

# ─── 4. 布尔值 bool ───
# 盒子只有两种可能：True / False
is_student = True
has_job = False
print(f"是学生？{is_student}，有工作？{has_job}")
print()

# ─── 5. 查看类型 ───
# type() 函数可以看盒子装的是哪种类型
print(f"name 的类型: {type(name)}")
print(f"age 的类型: {type(age)}")
print(f"height 的类型: {type(height)}")
print(f"is_student 的类型: {type(is_student)}")
print()

# ─── 6. 类型转换 ───
# 有时候需要把一种类型转成另一种
score_str = "95"        # 这是个字符串，不是数字！
score_int = int("95")   # 转成整数
print(f"score_str 是 {type(score_str)}，值='{score_str}'")
print(f"score_int 是 {type(score_int)}，值={score_int}，可以+5={score_int + 5}")
print()

# ─── 7. 小练习 ───
# 下面是两个待完成的小题，把你觉得对的代码写在 print() 里面

# 练习 A：算总价
# 已知下面三个变量的值，请算出一共多少钱
product = "笔记本"
price = 15.5
quantity = 3
total = price * quantity
print(f"买了{quantity}个{product}，总价 = {total} 元")

# 练习 B：自己来！在下面写代码
# 已知：你的名字、年龄、身高，用 print 打印一句话介绍自己
my_name = "crush"   # ← 改这里
my_age = 17           # ← 改这里
my_height = 16.5        # ← 改这里

# 在下面写你的 print 语句：
# (提示：照着练习 A 的 print 格式来写)
print(f"我叫{my_name}，今年{my_age}岁，身高{my_height}cm")