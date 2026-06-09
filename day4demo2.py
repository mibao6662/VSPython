# 让用户输入一个正整数 n
# 计算 1+2+3+...+n 的和并输出
# 输入：100
# 输出：5050
# 分别用 for 循环和 while 循环各写一遍
# 使用 for 循环计算 1 到 n 的和
i=1
sum=0
n=int(input("请输入一个整数"))
while i<=n:
    sum+=i
    i+=1
print(sum)

n=int(input("请输入一个整数"))
sum=0
for i in range(1,n+1):
    sum+=i
print(sum)    
    