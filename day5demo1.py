mylist=['1','2','3']
index = mylist.index('1')
print(index)
#更改第零位的列表值
mylist[0]="hello world"
print(mylist)
#追加一个元素到列表尾部
mylist.append(4)
print(mylist)
#追加一个单位容器里的元素到列表尾部
mylist.extend(['5','6','7'])
print(mylist)
#在指定下标处，插入指定的元素
mylist=[1,2,3,5]
mylist.insert(3,4)
print(mylist)
#删除索引值所在的列表元素
mylist=['1','2','3']
del mylist[1]
print(mylist)
#提出列表索引值处的列表元素并且赋值给另一个变量
mylist=['1','2','3']
element=mylist.pop(1)
print(mylist)
print(element)
#删除某元素再列表的第一个匹配项
mylist=['1','2','3']
mylist.remove('3')
print(mylist)
#清空列表所有元素
mylist=['1','2','3']
mylist.clear()
print(mylist)
#统计某元素在列表中的数量
mylist=[1,1,1,1,3,4,5,6,7]
count=mylist.count(1)
print(count)
#统计列表中有多少元素
mylist=[1,1,1,1,3,4,5,6,7]
num = len(mylist)
print(num)