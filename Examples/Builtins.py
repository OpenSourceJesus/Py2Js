'''Built-in functions: len, int, float, str, min, max, sum, abs.'''

def main ():
	arr = [3, 1, 4, 1, 5]
	print(len(arr))
	print(min(arr), max(arr))
	print(sum(arr))

	print(int(3.7))
	print(float(42))
	print(str(123) + 'abc')

	print(abs(-10))
	print(abs(3.14))

	text = 'hello'
	print(len(text))

if __name__ == '__main__':
	main ()