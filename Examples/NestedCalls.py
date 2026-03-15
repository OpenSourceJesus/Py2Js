'''Nested function calls and expressions.'''

def f (x):
	return x + 1

def g (x, y):
	return x * y

def main():
	print(f(1))
	print(f(f(1)))
	print(g(2, 3))
	print(f(g(2, 3)))
	print(min(1, 2, 3))
	print(max(1, 2, 3))

if __name__ == '__main__':
	main ()