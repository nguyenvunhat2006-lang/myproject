# DEMO PYTHON DAS

# 1.INPUT + OUTPUT + EP KIEU

name = input("Nhap ten cua ban:")
age = int(input("Nhap tuoi cua ban:"))
height = float(input("Nhap chieu cao cua ban:"))
wieght =float(input("Nhap can cua ban:"))

print("\n THONG TIN CUA BAN")
print("Ten:",name)
print("Tuoi:",age)
print("Chieu cao:",height)
print("Can nang:",wieght)

# 2.TOAN HOC

import math 
print("\n TOAN HOC")
print("Gia tri tuyet doi cua -10:",abs(-10))
print("Mu cua 2^5:",pow(2,5))
print("Lam tron 3.7:",round(3.7))
print("Max trong so 2 4 6 8:",max(2,4,6,8))
print("Min trong so 1 3 5 7:",min(1,3,5,7))
print("Uoc chung nho nhat cua 12,18:",math.gcd(12,18))
print("Can cua 16:",math.sqrt(16))

# 3.CHUOI
s = "  hello python  "
print("\n CHUOI")
print("DO dai chuoi:",len(s))
print("Viet hoa chuoi:",s.upper())
print("Ciet thuong chuoi:",s.lower())
print("Title chuoi:",s.title())
print("Xoa khoang trang o dau vaf cuoi:",s.strip())
s = s.replace("python","world")
print("Thay the chuoi:",s)
print("Tach chuoi:",s.split())

# 4.DANH SACH

numbers = [1,2,3,4,5,6,7,8,9]

print("\n Danh sach")
numbers.append(10)
print(numbers)
numbers.insert(0,0)
print(numbers)  
numbers.remove(0)
print(numbers)
numbers.pop()
print(numbers)  
numbers.sort(reverse=False)
print(numbers)
numbers.reverse()
print(numbers)
print("Tong chuoi:",sum(numbers))
print("So phan tu:",len(numbers))

for num in numbers:
    print(num)

# 5.STACK

stack = []
stack.append(1)
stack.append(2)

print("\n Stack pop:",stack.pop())

# 6.QUEU/DEQUE

import bisect
from collections import deque
queue = deque()
queue.append(10)
queue.append(20)
print(" Queue popleft:",queue.popleft())

# 7.SET
s1 = {1,2,3}
s2 = {3,4,5}
print("\n--- SET ---")
print("union:", s1 | s2)
print("intersection:", s1 & s2)
print("difference:", s1 - s2)

# 8.DICT

d = {"a": 1, "b": 2,}
print("\nDICT")
print(d.get("a"))
d["c"]=3
print(d.items())

# 9. LOGIC 
logic_list = [True, True, False]
print("\n--- LOGIC ---")
print("all:", all(logic_list))
print("any:", any(logic_list))

# 10. RANGE 
print("\n--- RANGE ---")

for i in numbers:
    print(i)

# 11.MAP/LAMBDA

print("M\nMAP")
a= list(map(lambda x: x*3,numbers))
print(a)

lent = list(map(len,["apple","banana","cherry"]))
print(lent)

# 12.HEAP

import heapq

heap = [5,1,4]
heapq.heapify(heap)
heapq.heappush(heap,0)
print("\nHEAP")
print(heapq.heappop(heap))

# 13.BISECT
import bisect
arr = [1,3,5,7,9]
bisect.insort(arr,4)
print("\nBISECT")
print(arr)

# 14.ITERTOOLS

import itertools
print("\nITERTOLLS")
print(list(itertools.combinations([1,2,3],2)))

# 15.FUNCTOOLS

from functools import lru_cache

@lru_cache(None)
def fib(n):
    if(n<=1):
       return n
    return fib(n-1)+ fib(n-2)
print("fib(10):",fib(10))

# 16.SYS

import sys
print("\nSYS")
print("Python version:",sys.version)

# 17.TIME

import time
start = time.time()
time.sleep(0.5)

print("Time:",time.time()-start)

# 18.RANDOM

import random
print("\nRAMDOM")
print(random.randint(1,100))

# 19.HAM DINH NGHIA

from math import sqrt

def tong(a,b):
    return a+b
def kiemtrachanle(n):
    return n%2==0
def snt(n):
    if(n<2):
        return 0
    for i in range(2,int(sqrt(n))+1):
        if(n%i==0):
            return 0
    return 1