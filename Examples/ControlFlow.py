'''Control flow: if/elif/else, for, while.'''

def main ():
	x = 10
	if x > 5:
		print('x is large')
	elif x > 0:
		print('x is positive')
	else:
		print('x is non-positive')

	for i in range(3):
		print('loop', i)

	n = 0
	while n < 3:
		print('while', n)
		n = n + 1

	# for-else: else runs if no break
	for i in range(3):
		if i == 2:
			break
	else:
		print('no break')
	print('done')

if __name__ == '__main__':
	main ()