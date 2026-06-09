my_set = {1,2,3,4,5,6,7,8,9}
my_set_empty = set()#创建一个空集合
print(my_set)
print(my_set_empty)

#为集合添加元素
my_set.add(10)
print(my_set)

#为集合添加多个元素
my_set.update([11,12,13])
print(my_set)

#删除集合元素
my_set.remove(1)
print(my_set)

#从集合冲随便取出一个元素
my_set.pop()
print(my_set)

#清空集合
my_set_1 = {1,2,3,4,5,6}
my_set_1.clear()
print(my_set_1)

#取两个集合的差集
my_set_a = {1,2,3,4,5}
my_set_b = {4,5,6,7,8}
my_set_c = my_set_a.difference(my_set_b)
print(my_set_a)
print(my_set_b)
print(my_set_c)

#消除两个集合的差集
my_set_a = {1,2,3,4,5}
my_set_b = {4,5,6,7,8}
my_set_a.difference_update(my_set_b)#消除my_set_a中与my_set_b相同的元素，结果是集合1中只剩下与集合2不同的元素，集合2不变
print(my_set_a)
print(my_set_b)

#2个集合合并
my_set_a = {1,2,3,4,5}
my_set_b = {4,5,6,7,8}  
my_set_c = my_set_a.union(my_set_b)
print(my_set_a)
print(my_set_b)
print(my_set_c)

#统计集合中的元素个数
my_set_a = {1,2,3,4,5}
num = len(my_set_a)
print(num)


#集合的遍历,集合里面的变量是不能用索引访问的，所以只能用for循环遍历集合中的元素，不能使用while循环遍历集合中的元素
my_set_a = {1,2,3,4,5}
for i in my_set_a:
    print(i)

