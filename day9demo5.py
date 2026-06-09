#五大数据类型的通用操作
my_string = 'hello world'
my_list = [1, 2, 3, 4, 5]
my_tuple = (1, 2, 3, 4, 5)
my_dict = {'key1': '1', 'key2': '3', 'key3': '5'}
my_set = {1, 2, 3, 4, 5}
#1.长度 len()
print(len(my_string))  #字符串的长度
print(len(my_list))  #列表的长度
print(len(my_tuple))  #元组的长度
print(len(my_dict))  #字典的长度
print(len(my_set))  #集合的长度
#MAX()和MIN()
print(max(my_string))  #字符串中最大的字符
print(max(my_list))  #列表中最大的元素
print(max(my_tuple))  #元组中最大的元素
print(max(my_dict))  #字典中最大的键
print(max(my_set))  #集合中最大的元素

print(min(my_string))  #字符串中最小的字符
print(min(my_list))  #列表中最小的元素
print(min(my_tuple))  #元组中最小的元素
print(min(my_dict))  #字典中最小的键
print(min(my_set))  #集合中最小的元素

#容器的通用转换
print(list(my_string))  #将字符串转换为列表,每个字符作为一个元素
print(tuple(my_list))  #将列表转换为元组
print(set(my_tuple))  #将元组转换为集合
print(set(my_string))  #将字符串转换为集合,每个字符作为一个元素,重复的字符只保留一个,并且无序
print(str(my_dict))  #将字典转换为字符串,格式为"{'key1': '1', 'key2': '3', 'key3': '5'}"

#通用排序操作(正向)
my_string1 = 'hello world'
my_list1 = [1, 3, 2, 5, 4]
my_tuple1 = (1, 3, 2, 5, 4)
my_dict1 = {'key1': '1', 'key2': '3', 'key3': '5'}
my_set1 = {1, 3, 2, 5, 4}
print(sorted(my_string1))  #将字符串中的字符排序,返回一个列表
print(sorted(my_list1))  #将列表中的元素排序,返回一个列表
print(sorted(my_tuple1))  #将元组中的元素排序,返回一个列表
print(sorted(my_dict1))  #将字典中的键排序,返回一个列表,value不参与排序
print(sorted(my_set1))  #将集合中的元素排序,返回一个列表

#反转排序
print(sorted(my_string1, reverse=True))  #将字符串中的字符反转排序,返回一个列表
print(sorted(my_list1, reverse=True))  #将列表中的元素反转排序,返回一个列表
print(sorted(my_tuple1, reverse=True))  #将元组中的元素反转排序,返回一个列表
print(sorted(my_dict1, reverse=True))  #将字典中的键反转排序,返回一个列表,value不参与排序
print(sorted(my_set1, reverse=True))  #将集合中的元素反转排序,返回一个列表