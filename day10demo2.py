#文件打开
f = open('E:\\VSPython\\测试.txt','r',encoding='utf-8')#以只读模式打开文件test.txt，返回一个文件对象f

#文件读取
content = f.read()#调用文件对象f的read方法，读取文件内容并赋值给变量content，读取的是整个文件的内容，返回一个字符串
print(content)#打印变量content的值，即文件内容

content2=f.readline()#调用文件对象f的readline方法，读取文件的一行内容并赋值给变量content2，返回一个字符串
print(content2)#打印变量content2的值，即文件的一行内容,读取的内容为空，因为之前已经读取了整个文件，文件指针已经移动到文件末尾，再次调用readline方法时没有内容可读，所以返回一个空字符串

content3=f.readlines()#调用文件对象f的readlines方法，读取文件的所有行内容并赋值给变量content3，返回一个列表，每个元素是文件的一行内容
print(content3)#打印变量content3的值，即文件的所有行内容组成的列表

for line in f:#使用for循环遍历文件对象f，每次迭代读取文件的一行内容并赋值给变量line，直到文件末尾
    print(line)#打印变量line的值，即文件的一行内容

#文件关闭
f.close()#调用文件对象f的close方法，关闭文件，释放系统资源

with open('E:\\VSPython\\测试.txt','r',encoding='utf-8') as f:#使用with语句打开文件test.txt，自动管理文件资源，确保文件在使用完后正确关闭
    content = f.read()#在with语句块内调用文件对象f的read方法，读取文件内容并赋值给变量content，读取的是整个文件的内容，返回一个字符串
    print(content)#打印变量content的值，即文件内容
    