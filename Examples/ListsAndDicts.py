'''Lists and dicts: literals, indexing, methods.'''

def main ():
	nums = [1, 2, 3, 4, 5]
	print(nums[0], nums[-1])
	print(len(nums))

	words = ['hello', 'world']
	words.append('!')
	print(words)

	data = {'name': 'Py2Js', 'version': 1}
	print(data['name'])
	data['version'] = 2
	print(data)

	# Tuple-like (list)
	a, b = [10, 20]
	print(a, b)

	empty_list = []
	empty_dict = {}
	print(len(empty_list), len(empty_dict))

if __name__ == '__main__':
	main ()