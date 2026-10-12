#1
num1 = float(input("Введите первое число: "))
op = input("Выберите операцию (+, -, *, /): ")
num2 = float(input("Введите второе число: "))

if op == "+":
    result = num1 + num2
elif op == "-":
    result = num1 - num2
elif op == "*":
    result = num1 * num2
elif op == "/":
    if num2 != 0:
        result = num1 / num2
    else:
        result = "Ошибка: деление на ноль!"
else:
    result = "Неверная операция!"

print("Результат:" , result)

#2

def plus(a, b):
    return a + b

def minus(a, b):
    return a - b

def umnozh(a, b):
    return a * b

def delenie(a, b):
    if b == 0:
        return "Ошибка: деление на ноль!"
    return a / b

num1 = float(input("Введите первое число: "))
op = input("Выберите операцию (+, -, *, /): ")
num2 = float(input("Введите второе число: "))

# Вызов нужной функции через простые условия
if op == "+":
    result = plus(num1, num2)
elif op == "-":
    result = minus(num1, num2)
elif op == "*":
    result = umnozh(num1, num2)
elif op == "/":
    result = delenie(num1, num2)
else:
    result = "Неверная операция!"

print("Результат:",result)
#3
result = float(input("Введи число: "))
while True:
    print("Текущий результат:", result)
    op = input("Действие (+, -, *, /) или 'стоп': ")
    if op == 'стоп':
        break
    if op not in ('+', '-', '*', '/'):
        print("Такой операции нет, попробуй еще раз.")
        continue
    num = float(input("Введи следующее число: "))
    if op == "+":
        result = result + num
    elif op == "-":
        result = result - num
    elif op == "*":
        result = result * num
    elif op == "/":
        if num == 0:
            print("На ноль делить нельзя!")
        else:
            result = result / num
#4
import math
class SimpleEngineeringCalc:
    def power(self, base, exp):
        return base ** exp
    def sqrt(self, num):
        if num < 0:
            return "Ошибка: корень из отрицательного числа!"
        return math.sqrt(num)
    def ln(self, num):
        if num <= 0:
            return "Ошибка: логарифм возможен только для чисел больше нуля!"
        return math.log(num)
    def log10(self, num):
        if num <= 0:
            return "Ошибка: логарифм возможен только для чисел больше нуля!"
        return math.log10(num)
    def log(self, num, base):
        if num <= 0 or base <= 0 or base == 1:
            return "Ошибка: неверные значения для логарифма!"
        return math.log(num, base)
    def sin(self, angle):
        return math.sin(math.radians(angle))
    def cos(self, angle):
        return math.cos(math.radians(angle))
calc = SimpleEngineeringCalc()
print("Простой инженерный калькулятор")
print("1 - Возвести в степень")
print("2 - Извлечь квадратный корень")
print("3 - Натуральный логарифм (ln)")
print("4 - Логарифм по основанию 10 (log10)")
print("5 - Логарифм с произвольным основанием")
print("6 - Синус (в градусах)")
print("7 - Косинус (в градусах)")
choice = input("Выбери действие (1-7): ")

if choice == "1":
    num = float(input("Введи число: "))
    exp = float(input("Введи степень: "))
    print("Результат:",calc.power(num, exp))

elif choice == "2":
    num = float(input("Введи число для корня: "))
    print("Результат:", {calc.sqrt(num)})

elif choice == "3":
    num = float(input("Введи число для ln: "))
    print("Результат:" ,calc.ln(num))

elif choice == "4":
    num = float(input("Введи число для log10: "))
    print("Результат:",calc.log10(num))

elif choice == "5":
    num = float(input("Введи число: "))
    base = float(input("Введи основание логарифма: "))
    print("Результат:",calc.log(num, base))

elif choice == "6":
    angle = float(input("Введи угол в градусах: "))
    print("Результат:",calc.sin(angle))

elif choice == "7":
    angle = float(input("Введи угол в градусах: "))
    print("Результат:", calc.cos(angle))

else:
    print("Такого выбора нет.")
