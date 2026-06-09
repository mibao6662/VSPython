#打开测试文件，以读取形式打开
with open('E:\\VSPython\\测试.txt','r',encoding='utf-8') as f:
    #读取文件内容
    content = f.read()#调用文件对象f的read方法，读取文件内容并赋值给变量content，读取的是整个文件的内容，返回一个字符串
    count = content.count('7')#调用字符串对象content的count方法，统计字符串'7'在content中出现的次数，并赋值给变量count
    print(f"字符串'7'在文件中出现了{count}次")#关闭文件，释放系统资源

#读取内容一行一行判断
with open('E:\\VSPython\\测试.txt','r',encoding='utf-8') as f:
    count = 0
    for line in f:
        if '7' in line:
            count +=1#调用字符串对象line的in运算符，判断字符串'7'是否在line中出现，如果出现则将count变量加1 
            print(f"字符串'7'在文件中出现了{count}次")#关闭文件，释放系统资源
