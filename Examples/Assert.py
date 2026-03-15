'''Assert statements.'''

def div (a, b):
	assert b != 0, 'division by zero'
	return a / b

def main ():
	print(div(10, 2))
	try:
		div (1, 0)
	except Exception as e:
		print('expected:', e)

if __name__ == '__main__':
	main ()