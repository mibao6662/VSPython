#while遍历列表
def list_while_func():
    mylist = [1,2,3,4,5]
    index = 0
    while index < len(mylist):
        element = mylist[index]
        print(element)
        index = index + 1
list_while_func()


#for循环遍历列表
def list_for_func():
    mylist = [1,2,3,4,5]
    for element in mylist:
        print(element)
list_for_func()