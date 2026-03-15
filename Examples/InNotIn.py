'''Membership: in and not in.'''

def main ():
	arr = [1, 2, 3]
	print(1 in arr)
	print(0 in arr)
	print(2 not in arr)

	text = 'hello'
	print('h' in text)
	print('x' not in text)

if __name__ == '__main__':
	main ()