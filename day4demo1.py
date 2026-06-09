# 用嵌套循环打印九九乘法表
# 输出格式：
# 1×1=1
# 1×2=2  2×2=4
# 1×3=3  2×3=6  3×3=9
# ...
# 1×9=9  2×9=18  ...  9×9=81
# 提示：外层控制行，内层控制列
i = 1
while i <= 9:
    j = 1
    while j <= i:
        print(j, "×", i, "=", i*j, end="  ") 
        j += 1
    print() #输出一个空内容，就是换一行
    i += 1
    

#用for来写
    n=int(input('输入一个整数'))
i=0
for i in range(1,n+1):
    j=0
    for j in range(1,i+1): 
        print(f"{j}*{i}={j*i}\t",end=' ')