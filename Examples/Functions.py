'''Functions: definitions, returns, default args.'''

def greet (name):
	return 'Hello, ' + name + '!'

def add (a, b):
	return a + b

def power (base, exp=2):
	result = 1
	for _ in range(exp):
		result = result * base
	return result

def main ():
	print(greet('World'))
	print(add(3, 7))
	print(power(3))
	print(power(2, 10))

if __name__ == '__main__':
	main ()