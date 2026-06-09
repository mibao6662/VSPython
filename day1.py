"""用python设计第一个游戏"""
import random
chance = 5
used = 0
answer = random.randint(1,100)
while chance > 0:
    temp = input("不妨猜一下我现在心里想的是哪个数字:")
    guess = int(temp)
    used = used + 1
    if guess == answer:
        print("恭喜你用了",used,"次猜中")
        break
    else:
        chance = chance - 1
        if guess > answer:
            print("大了")
        else:
            print("小了")
        if chance > 0:
            print("还剩下",chance,"次机会")  
        else:
            print("机会用完了,正确答案是",answer)
print("游戏结束，不玩了!")
 