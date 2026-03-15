'''Arithmetic and comparisons.'''

def main ():
	a = 10
	b = 3
	print(a + b, a - b, a * b, a / b)
	print(a // b, a % b, a ** 2)

	print(a == 10, a != 0, a < 20, a >= 10)
	print(True and False, True or False, not False)

	x = 5
	x += 1
	x *= 2
	print(x)

if __name__ == '__main__':
	main ()