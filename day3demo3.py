# 写一个简易 BMI 计算器
# 用户输入身高（米）和体重（公斤）
# 计算 BMI = 体重 / (身高 × 身高)
# 然后根据 BMI 输出：
# < 18.5 → 偏瘦
# 18.5 ~ 24 → 正常
# 24 ~ 28 → 偏胖
# >= 28   → 肥胖
# 注意边界情况：18.5 算正常，24 算正常，28 算肥胖
height = float(input("请输入你的身高:"))
weight = float(input("请输入你的体重:"))
BMI = weight/(height**2)
if BMI < 18.5:
    print("偏瘦")
elif 18.5 <= BMI <= 24:
    print("正常")
elif 24 < BMI < 28:
    print("偏胖")
elif BMI >=28:
    print("肥胖")
