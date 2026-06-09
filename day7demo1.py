#通过下标索引取值
my_str = "hello world"
value = my_str[0]
value2 = my_str[-7]
print(value)
print(value2)
#字符串是无法修改的
# my_str[0] = "H"  #会报错

#查找特定信息的下标索引值
value3 = my_str.index("world")
print(value3)  # 输出的是字符串中"world"的第一个字母'w'的下标索引值

#字符串的的替换
new_str = my_str.replace("world", "python")  #替换后会返回一个新的字符串对象，原字符串不变
print(new_str)  # 输出替换后的字符串
print(my_str)   # 输出原字符串，验证其未被修改

#字符串的分割，按照指定的分隔符将字符串分割成多个部分，返回一个列表
my_str = "hello world"
split_str = my_str.split(" ")  #以空格为分隔符进行分割
print(split_str)  # 输出分割后的列表


#字符串的规整操作()去除字符串两端的空白字符
my_str = "  hello world  "
print(my_str)  # 输出原字符串
new_str = my_str.strip()  # 去除字符串两端的空白字符
print(new_str)  # 输出规整后的字符串

#字符串的规整操作()取出前后指定的字符
my_str = "www.hello.com"
print(my_str)  # 输出原字符串
new_str = my_str.strip("w.com")  # 去除字符串两端的指定字符,去除时会从字符串的两端开始逐个去除，直到遇到不在指定字符集合中的字符为止
print(new_str)  # 输出规整后的字符串

#统计字符串中某个字符出现的次数
my_str = "hello world"
count = my_str.count("l")  #统计字符串中'l'出现的次数
print(count)  # 输出字符'l'在字符串中出现的次数

#统计字符串的长度
my_str = "hello world"
lenth = len(my_str)  #统计字符串的长度
print(lenth)  # 输出字符串的长度