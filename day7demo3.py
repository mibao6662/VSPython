#练习分割字符串
my_str = "ittheina itcast boxuegu"
#统计字符串中it的个数
num = my_str.count("it")
print(num)

#将字符串中的空格全部替换为|
new_str = my_str.replace(" ", "|")
print(new_str)

#将字符串以|为分隔符进行分割，得到一个列表,分割完后返回的是一个列表
my_list = new_str.split("|")
print(my_list)