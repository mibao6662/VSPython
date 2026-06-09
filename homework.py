account = 10000 
n = 20   
for n in range(1,21):
    import random
    num= random.randint(1,10)
    if num >5:
        account = account - 1000
        print('员工',n,"发放工资1000元","账户余额还剩",account,"元")
    else:
        print('员工', n, "未达标，本月不发工资")
        continue
    if account == 0:
        print("工资发完了，下个月再来吧!")
        break
        

