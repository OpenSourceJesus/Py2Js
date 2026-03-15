'''Range and loops.'''

def main ():
	for i in range(5):
		print(i)

	for i in range(2, 6):
		print(i)

	for i in range(0, 10, 2):
		print(i)

	total = 0
	for k in range(10):
		total = total + k
	print('sum 0..9:', total)

if __name__ == '__main__':
	main ()