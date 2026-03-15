"""Tests for py2js transpiler."""

from py2js import transpile


def test_print():
	js = transpile("print(1, 2, 3)")
	assert "console.log(1, 2, 3)" in js


def test_class_and_method():
	py = """
class C:
	def __init__(self, x):
		self.x = x
	def get(self):
		return self.x
"""
	js = transpile(py)
	assert "var C = function(x)" in js
	assert "C.prototype.__init__ = function(x)" in js
	assert "C.prototype.get = function()" in js
	assert "this.__init__.apply(this, arguments)" in js


def test_range_and_for():
	js = transpile("for i in range(5):\n    print(i)")
	assert "__range(5)" in js
	assert "for (const i of __range(5))" in js
	assert "console.log(i)" in js


def test_list_comprehension():
	js = transpile("x = [i * 2 for i in range(10)]")
	assert "const _r = []" in js or "_r.push" in js
	assert "for (const i of __range(10))" in js


def test_if_else():
	js = transpile("if True:\n    a = 1\nelse:\n    a = 2")
	assert "if (true)" in js
	assert "a = 1" in js
	assert "a = 2" in js


def test_builtins():
	js_len = transpile("len(x)")
	assert ".length" in js_len
	js = transpile("len([1,2,3])")
	assert ".length" in js
	js = transpile("int(3.7)")
	assert "Math.floor" in js
	js = transpile("str(42)")
	assert "String(42)" in js


def test_no_runtime():
	js = transpile("print(1)", include_runtime=False)
	assert "__range" not in js
	assert "console.log(1)" in js


def test_constants():
	js = transpile("x = True; y = False; z = None")
	assert "true" in js and "false" in js and "null" in js
