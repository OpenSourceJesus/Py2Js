'''Simple stack implemented with a class.'''

class Stack:
	def __init__ (self):
		self.items = []

	def push (self, x):
		self.items.append(x)

	def pop (self):
		return self.items.pop()

	def size (self):
		return len(self.items)

def main():
	s = Stack()
	s.push(1)
	s.push(2)
	s.push(3)
	print(s.size())
	print(s.pop())
	print(s.pop())
	print(s.pop())

if __name__ == '__main__':
	main ()