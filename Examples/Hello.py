'''Simple example: classes and print (PythonJS-style output).'''

class Greeter:
	def __init__ (self, name):
		self.name = name

	def greet (self):
		return 'Hello, ' + self.name + '!'

def main ():
	g = Greeter('World')
	print(g.greet())

if __name__ == '__main__':
	main ()