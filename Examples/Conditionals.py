'''Conditional expressions and nested if.'''

def main ():
	x = 10
	y = 20
	bigger = x if x > y else y
	print(bigger)

	score = 85
	if score >= 90:
		grade = 'A'
	elif score >= 80:
		grade = 'B'
	elif score >= 70:
		grade = 'C'
	else:
		grade = 'F'
	print(grade)

	n = 0
	if n:
		print('truthy')
	else:
		print('falsy')

if __name__ == '__main__':
	main ()