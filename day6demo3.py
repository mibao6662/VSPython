#定义一个元组
s1 = ('周杰伦',11,['football','music'])
#查询年龄所在的下标
index = s1.index(11)
print(index)
#输出名字
name = s1[0]
print(name)
#删除football
del s1[2][0]
#增加爱好2 coding
s1[2].append('coding')
print(s1)