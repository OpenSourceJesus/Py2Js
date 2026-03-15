'''Try/except and raise.'''

def risky (x):
	if x < 0:
		raise Exception('negative')
	return x * 2

def main ():
	try:
		print(risky(5))
		print(risky(-1))
	except Exception as e:
		print('caught:', e)

	try:
		print(risky(10))
	except Exception as e:
		print('error', e)
	finally:
		print('done')

if __name__ == '__main__':
	main ()