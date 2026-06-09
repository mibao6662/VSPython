#序列的切片
my_list = [1,2,3,4,5,6,7,8,9]
my_list2 = my_list[1:4:1]#从索引1开始到索引4结束，步长为1
print(my_list2)

#tuple的切片
my_tuple = (1,2,3,4,5,6,7,8,9)
my_tuple2 = my_tuple[1:4:1]#从索引1开始到索引4结束，步长为1
print(my_tuple2)


#str的切片
my_str = "hello world"
my_str2 = my_str[ ::2]#从索引0开始到索引结束，步长为2
print(my_str2)

#str的切片
my_str3 = my_str[::]#从索引0开始到索引结束，步长为-1
print(my_str3)


#对列表进行切片
my_list2 = [1,2,3,4,5,6,7,8,9]
my_list3 = my_list2[3:1:-1]#从索引3开始到索引1结束，步长为-1
print(my_list3)

#对元组进行切片，从头开始，到尾结束，步长为-2
my_tuple2 = (1,2,3,4,5,6,7,8,9)
my_tuple3 = my_tuple2[:: -2]#从索引0开始到索引结束，步长为-2
print(my_tuple3)