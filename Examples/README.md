# Py2Js Examples

Example Python files that transpile to JavaScript with `python -m py2js <file.py> -o out.js` then run with `node out.js`.

| Example | Description |
|--------|-------------|
| **Hello.py** | Classes, `__init__`, methods, `print` |
| **Functions.py** | Function defs, return, default args |
| **ControlFlow.py** | `if`/`elif`/`else`, `for`, `while`, `for`-`else` |
| **ListsAndDicts.py** | List/dict literals, indexing, `.append` |
| **Comprehensions.py** | List and dict comprehensions |
| **Builtins.py** | `len`, `int`, `float`, `str`, `min`, `max`, `sum`, `abs` |
| **Classes.py** | Multiple classes, `Point`, `Counter` |
| **Recursion.py** | Factorial and Fibonacci |
| **TryExcept.py** | `try`/`except`/`finally`, `raise` |
| **AssertDemo.py** | `assert` |
| **MathOps.py** | Arithmetic, comparisons, `and`/`or`/`not`, augassign |
| **RangeLoops.py** | `range(n)`, `range(a,b)`, `range(a,b,s)` |
| **Strings.py** | String concat, `len`, indexing |
| **InNotIn.py** | `in` and `not in` |
| **Conditionals.py** | Ternary `x if c else y`, nested `if` |
| **SimpleStack.py** | Class with list (`.append`→`.push`) |
| **NestedCalls.py** | Nested function and built-in calls |
| **Constants.py** | Literals: numbers, strings, True/False/None |
| **Slices.py** | List slicing `a[1:4]`, `a[:3]`, etc. |
| **GlobalDemo.py** | `global` declaration |
| **MultipleReturns.py** | Different return paths |

Run all (from project root):

```bash
for f in Examples/*.py; do
  python -m py2js "$f" -o /tmp/out.js && node /tmp/out.js
done
```