'''Multiple return paths.'''

def sign (n):
	if n > 0:
		return 1
	elif n < 0:
		return -1
	else:
		return 0

def main ():
	print(sign(5))
	print(sign(-3))
	print(sign(0))

if __name__ == '__main__':
	main ()