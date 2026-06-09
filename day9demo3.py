#字典的格式
dict = {"key": "value"}

#字典的定义
dict1 = {"name": "张三", "age": 18, "gender": "男"}
print(dict1)

#基于键访问字典中的值
print(dict1["name"])

#字典的嵌套，但是key必须是不可变类型，不能是字典类型
dict2 = {"李四":{"语文": 90, "数学": 95}, "王五":{"语文": 85, "数学": 80}}#字典的嵌套，字典中的值是一个字典
print(dict2["李四"]["语文"])
print(dict2["王五"]["数学"])

#在字典内新增元素
dict1["hobby"] = "篮球"#在字典内新增一个键值对，键为hobby，值为篮球
print(dict1)

#修改字典中的元素
dict1["age"] = 19#修改字典中的age键对应的值为19
print(dict1)

#删除字典中的元素
hobby1 = dict1.pop("hobby")#删除字典中的hobby键值对
print(hobby1)
print(dict1)
 
#清除字典中的所有元素
dict1.clear()#清除字典中的所有元素，字典变成一个空字典
print(dict1)

#取得字典中全部的键
keys = dict2.keys()#取得字典中的全部键，返回一个视图对象
print(keys)

#遍历字典(方法1)
for key in keys:#遍历字典中的键    
    print(key, dict2[key])

#遍历字典(方法2)
for key in dict2:#直接遍历字典，默认遍历的是字典中的键
    print(key, dict2[key])

#统计字典中的元素个数
dict1 = {"name": "张三", "age": 18, "gender": "男"}
num = len(dict1)#统计字典中的元素个数，返回字典中键值对的数量
print(num)