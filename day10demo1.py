#让函数有多个返回值
def get_test_return():
    return 1,"hello",True#函数可以返回多个值，返回值之间用逗号分隔，返回的类型是不受限制的，可以是任意类型的值
x,y,z=get_test_return()
print(x,y,z)

#位置参数
def test(a,b,c):
    print(a,b,c)
test(4,5,6)

#关键字参数
def test(a,b,c):
    print(a,b,c)    
test(c=3,b=2,a=1)

#缺省参数
def test(a,b,c=3):#c是缺省参数，调用函数时可以不传c的值，默认使用3
    print(a,b,c)
test(1,2)#调用函数时不传c的值，默认使用3
test(1,2,4)#调用函数时传c的值，覆盖默认值3，使用4

#可变参数(位置参数)
def test(*args):#args是一个元组，接收任意数量的位置参数
    print(args)
test(1,2,3)#调用函数时传入任意数量的位置参数，args接收这些参数并组成一个元组
test(4,5)#调用函数时传入任意数量的位置参数，args接收这些参数并组成一个元组
test()#调用函数时不传入任何参数，args接收一个空元组
#可变参数(关键字参数)

def test(**kwargs):#kwargs是一个字典，接收任意数量的关键字参数,但是要满足键值对的格式，即每个参数都要有一个对应的值 
    print(kwargs)
test(a=1,b=2,c=3)#调用函数时传入任意数量的关键字参数，kwargs接收这些参数并组成一个字典
test(x=4,y=5)#调用函数时传入任意数量的关键字参数，kwargs接收这些参数并组成一个字典
test()#调用函数时不传入任何参数，kwargs接收一个空字典

#匿名参数
def test_func(compute):
    result = compute(1,2)#调用compute函数，传入参数1和2，compute函数的返回值赋给result变量
    print(result)

def compute(x,y):
    return x+y#compute函数返回x和y的和

test_func(compute)#调用test_func函数，传入compute函数作为参数，test_func函数内部调用compute函数并打印结果

