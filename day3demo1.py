score =int(input("请输入你的成绩:"))
if 0<= score <60:
    lelve = "F"
elif 60<= score <70:
    lelve = "D"
elif 70<= score <80:
    lelve = "C"
elif 80<= score <90:
    lelve = "B"
elif 90<= score <=100:
    lelve = "A"
print(lelve)