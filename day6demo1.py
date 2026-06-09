#元组是使用小括号定义
(1,2,3,4,5,6)
#定义元组变量
t1 = (1,2,3,4,5,6)
#定义空元组
t2 = ()
t3 = tuple()
#元组的嵌套
t4 = ((1,2,3),(4,5,6))
#下标索引取元素6
print(t4[1][2])

#index操作
t6 = ('1','2','3')
index = t6.index('2')
print(index)

#count统计方法
t7 = (1,1,1,2,3,4)
count = t7.count(1)
print(count)

#len统计长度
t8 = (1,2,3,4,5)
num = len(t8)
print(num)