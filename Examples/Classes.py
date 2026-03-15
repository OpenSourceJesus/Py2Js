'''Classes: multiple classes, methods, attributes.'''

class Point:
	def __init__ (self, x, y):
		self.x = x
		self.y = y

	def distance (self):
		return (self.x * self.x + self.y * self.y) ** 0.5

	def add (self, other):
		return Point(self.x + other.x, self.y + other.y)

class Counter:
	def __init__ (self):
		self.value = 0

	def inc (self):
		self.value = self.value + 1

	def get (self):
		return self.value

def main ():
	p = Point(3, 4)
	print(p.x, p.y)
	print(p.distance())

	q = p.add(Point(1, 0))
	print(q.x, q.y)

	c = Counter()
	c.inc()
	c.inc()
	print(c.get())

if __name__ == '__main__':
	main ()