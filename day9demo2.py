my_list = [1,2,3,4,5,6,7,8,9,9,9]
my_set = set()#创建一个空集合
for element in my_list:#遍历列表中的元素
    my_set.add(element)#将元素添加到集合中
print(my_set)#输出集合，集合中没有重复的元素

