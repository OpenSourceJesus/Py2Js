'''List and dict comprehensions.'''

def main ():
	squares = [x * x for x in range(5)]
	print(squares)

	evens = [n for n in range(10) if n % 2 == 0]
	print(evens)

	table = {str(i): i * 2 for i in range(5)}
	print(table)

	pairs = [[i, i * 2] for i in range(3)]
	print(pairs)

	matrix = [[i + j for j in range(3)] for i in range(3)]
	print(matrix)

if __name__ == '__main__':
	main ()