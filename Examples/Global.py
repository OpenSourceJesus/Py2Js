'''Global variable.'''

count = 0

def inc ():
	global count
	count = count + 1

def main ():
	global count
	inc ()
	inc ()
	print(count)

if __name__ == '__main__':
	main ()