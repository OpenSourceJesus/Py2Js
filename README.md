# Py2Js

A **Python to optimized JavaScript** translator inspired by [PythonJS](https://pythonjs.blogspot.com/) and [Rusthon](https://rusthon-lang.blogspot.com/). It parses Python with the standard `ast` module and emits clean, fast JavaScript.

## Features

- **Prototype-based classes** — Python `class` and `def __init__` become JS constructor + `ClassName.prototype.method`
- **Minimal runtime** — Only a small `__range()` helper for `range()`; no heavy runtime
- **Built-in mappings** — `print` → `console.log`, `len(x)` → `x.length`, `int`/`float`/`str` → `Number`/`String`, etc.
- **List/dict literals** — Native `[]` and `{}`
- **List/dict comprehensions** — Transpiled to `for...of` loops with array/object accumulation
- **Control flow** — `if`/`for`/`while`/`try`/`except` with correct semantics (including `for`/`while`-`else`)

## Install

From the project root:

```bash
pip install -e .
```

Or run without installing:

```bash
python -m py2js Examples/hello.py -o out.js
```

## Usage

**CLI**

```bash
# stdin → stdout
python -m py2js < script.py

# file → file
python -m py2js script.py -o script.js

# Options
python -m py2js script.py -o script.js --no-runtime --indent "  "
```

**API**

```python
from py2js import transpile

js = transpile("""
class Greeter:
    def __init__(self, name):
        self.name = name
    def greet(self):
        return "Hello, " + self.name + "!"

g = Greeter("World")
print(g.greet())
""")
print(js)
```

## Output style (PythonJS/Rusthon-like)

- **Classes**: `var ClassName = function(...) { this.__init__.apply(this, arguments); };` and `ClassName.prototype.__init__ = function(...) { ... };`
- **Methods**: `ClassName.prototype.methodName = function(...) { ... };`
- **`self`**: Omitted in JS; `this` is used as the instance

## Supported Python constructs

- Functions, async functions
- Classes with `__init__` and methods
- Assignments (including tuple unpacking)
- `if` / `elif` / `else`, `for` / `while` (with `else` and `break`/`continue`)
- `try` / `except` / `finally`, `raise`, `assert`
- Expressions: literals, names, comparisons, `and`/`or`/`not`, arithmetic, subscript, attribute, call
- List/dict/tuple literals, list/dict comprehensions, lambda
- `print`, `range`, `len`, `int`, `float`, `str`, `list`, `dict`, `min`, `max`, `sum`, `abs`
- Imports are commented out (no runtime resolution)

## References

- [PythonJS blog](https://pythonjs.blogspot.com/) — Original Python→JS ideas and WebWorkers/Go backends
- [Rusthon blog](https://rusthon-lang.blogspot.com/) — Fork with faster JS and benchmarks

## License

MIT
