'''Recursion: factorial, fibonacci.'''

def factorial (n):
	if n <= 1:
		return 1
	return n * factorial(n - 1)

def fib (n):
	if n <= 1:
		return n
	return fib(n - 1) + fib(n - 2)

def main ():
	print(factorial(5))
	print(fib(10))

if __name__ == '__main__':
	main ()