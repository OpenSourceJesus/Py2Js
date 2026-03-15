"""
AST-based Python to JavaScript transpiler.

Produces optimized JS: prototype-based classes, native arrays/objects,
console.log for print, minimal runtime. Uses Python's ast module for parsing.
"""

import ast
import re
from typing import Any, Optional


# Python 3.8+ uses ast.Constant for literals; older use Num, Str, NameConstant
def _get_constant_value(node: ast.expr) -> Any:
	if isinstance(node, ast.Constant):
		return node.value
	# Python < 3.8
	_cls = getattr(ast, "Num", None)
	if _cls is not None and isinstance(node, _cls):
		return node.n
	_cls = getattr(ast, "Str", None)
	if _cls is not None and isinstance(node, _cls):
		return node.s
	_cls = getattr(ast, "NameConstant", None)
	if _cls is not None and isinstance(node, _cls):
		return node.value
	raise ValueError(f"Not a constant: {type(node)}")


def _is_constant(node: ast.expr) -> bool:
	types = (ast.Constant,)
	for name in ("Num", "Str", "NameConstant"):
		cls = getattr(ast, name, None)
		if cls is not None:
			types = types + (cls,)
	return isinstance(node, types)


class Py2JsVisitor(ast.NodeVisitor):
	"""Walks Python AST and emits JavaScript source."""

	BINOP_MAP = {
		ast.Add: "+",
		ast.Sub: "-",
		ast.Mult: "*",
		ast.Div: "/",
		ast.FloorDiv: "/",
		ast.Mod: "%",
		ast.Pow: "**",
		ast.LShift: "<<",
		ast.RShift: ">>",
		ast.BitOr: "|",
		ast.BitXor: "^",
		ast.BitAnd: "&",
	}

	CMPOP_MAP = {
		ast.Eq: "===",
		ast.NotEq: "!==",
		ast.Lt: "<",
		ast.LtE: "<=",
		ast.Gt: ">",
		ast.GtE: ">=",
		ast.Is: "===",
		ast.IsNot: "!==",
		ast.In: "in",
		ast.NotIn: "in",
	}

	def __init__(self, indent: str = " ", indent_level: int = 0):
		self.indent_str = indent
		self.indent_level = indent_level
		self._lines: list[str] = []
		self._buffer: list[str] = []
		self._in_class: Optional[str] = None
		self._in_function: Optional[str] = None
		self._scope_stack: list[set[str]] = [set()]
		self._class_names: set[str] = set()
		self._global_names_stack: list[set[str]] = []

	def _indent(self) -> str:
		return self.indent_str * self.indent_level

	def _emit(self, s: str) -> None:
		self._buffer.append(s)

	def _emit_line(self, s: str = "") -> None:
		if self._buffer:
			self._lines.append(self._indent() + "".join(self._buffer))
			self._buffer = []
		if s:
			self._lines.append(self._indent() + s)

	def _flush(self) -> None:
		if self._buffer:
			self._lines.append(self._indent() + "".join(self._buffer))
			self._buffer = []

	def _expr(self, node: ast.expr) -> str:
		"""Return JS expression string for node. Doesn't modify _lines."""
		if node is None:
			return ""
		visitor = Py2JsVisitor(
			indent=self.indent_str,
			indent_level=0,
		)
		visitor._lines = []
		visitor._buffer = []
		visitor._scope_stack = [set()]
		visitor._in_class = self._in_class
		visitor._class_names = self._class_names
		return visitor._visit_expr(node)

	def _visit_expr(self, node: ast.expr) -> str:
		"""Dispatch expression and return JS string."""
		if isinstance(node, ast.BinOp):
			return self._binop(node)
		if isinstance(node, ast.UnaryOp):
			return self._unaryop(node)
		if isinstance(node, ast.Compare):
			return self._compare(node)
		if isinstance(node, ast.BoolOp):
			return self._boolop(node)
		if isinstance(node, ast.Call):
			return self._call(node)
		if isinstance(node, ast.Name):
			return self._name(node)
		if isinstance(node, ast.Attribute):
			return self._attribute(node)
		if isinstance(node, ast.Subscript):
			return self._subscript(node)
		if isinstance(node, ast.List):
			return self._list(node)
		if isinstance(node, ast.Dict):
			return self._dict(node)
		if isinstance(node, ast.Tuple):
			return self._tuple(node)
		if isinstance(node, ast.Lambda):
			return self._lambda(node)
		if isinstance(node, ast.ListComp):
			return self._listcomp(node)
		if isinstance(node, ast.DictComp):
			return self._dictcomp(node)
		if isinstance(node, ast.IfExp):
			return self._ifexp(node)
		if isinstance(node, ast.Slice):
			return self._slice(node)
		if _is_constant(node):
			return self._constant(node)
		if isinstance(node, ast.Starred):
			return "..." + self._visit_expr(node.value)
		if isinstance(node, ast.FormattedValue):
			return self._formatted_value(node)
		if isinstance(node, ast.JoinedStr):
			return self._joined_str(node)
		raise NotImplementedError(f"Unsupported expression: {type(node).__name__}")

	def _constant(self, node: ast.expr) -> str:
		v = _get_constant_value(node)
		if v is True:
			return "true"
		if v is False:
			return "false"
		if v is None:
			return "null"
		if isinstance(v, str):
			return repr(v)  # JS and Python string repr are compatible for simple strings
		if isinstance(v, (int, float)):
			if isinstance(v, float) and (v != v or v == float("inf") or v == float("-inf")):
				if v != v:
					return "NaN"
				return "Infinity" if v > 0 else "-Infinity"
			return repr(v)
		if isinstance(v, bytes):
			return "new Uint8Array(" + str(list(v)) + ")"
		return repr(v)

	def _name(self, node: ast.Name) -> str:
		id_ = node.id
		if id_ == "True":
			return "true"
		if id_ == "False":
			return "false"
		if id_ == "None":
			return "null"
		if id_ == "self" and self._in_class:
			return "this"
		return id_

	def _binop(self, node: ast.BinOp) -> str:
		left = self._visit_expr(node.left)
		right = self._visit_expr(node.right)
		op = self.BINOP_MAP.get(type(node.op))
		if op is None:
			raise NotImplementedError(f"BinOp {type(node.op).__name__}")
		if isinstance(node.op, ast.FloorDiv):
			return f"Math.floor({left} / {right})"
		if isinstance(node.op, ast.Pow):
			return f"Math.pow({left}, {right})"
		return f"({left} {op} {right})"

	def _unaryop(self, node: ast.UnaryOp) -> str:
		operand = self._visit_expr(node.operand)
		if isinstance(node.op, ast.USub):
			return f"(-{operand})"
		if isinstance(node.op, ast.UAdd):
			return f"(+{operand})"
		if isinstance(node.op, ast.Not):
			return f"(!{operand})"
		if isinstance(node.op, ast.Invert):
			return f"(~{operand})"
		raise NotImplementedError(f"UnaryOp {type(node.op).__name__}")

	def _compare(self, node: ast.Compare) -> str:
		left = self._visit_expr(node.left)
		chain = []
		for op, right in zip(node.ops, node.comparators):
			r = self._visit_expr(right)
			js_op = self.CMPOP_MAP.get(type(op))
			if type(op).__name__ == "In":
				chain.append(f"{r}.includes({left})")
			elif type(op).__name__ == "NotIn":
				chain.append(f"!{r}.includes({left})")
			else:
				chain.append(f"{left} {js_op} {r}")
			left = r
		if not chain:
			return "true"
		return "(" + " && ".join(chain) + ")"

	def _boolop(self, node: ast.BoolOp) -> str:
		op = " && " if isinstance(node.op, ast.And) else " || "
		return "(" + op.join(self._visit_expr(v) for v in node.values) + ")"

	def _call(self, node: ast.Call) -> str:
		fn = node.func
		if isinstance(fn, ast.Name):
			name = fn.id
			if name == "print":
				args_js = ", ".join(self._visit_expr(a) for a in node.args)
				return f"console.log({args_js})"
			if name == "range":
				return self._range_call(node)
			if name == "len":
				if node.args:
					return f"__len({self._visit_expr(node.args[0])})"
				return "0"
			if name == "int":
				if node.args:
					return f"Math.floor(Number({self._visit_expr(node.args[0])}))"
				return "0"
			if name == "float":
				if node.args:
					return f"Number({self._visit_expr(node.args[0])})"
				return "NaN"
			if name == "str":
				if node.args:
					return f"String({self._visit_expr(node.args[0])})"
				return '""'
			if name == "abs":
				if node.args:
					return f"Math.abs({self._visit_expr(node.args[0])})"
				return "NaN"
			if name == "min":
				if len(node.args) == 1:
					arg = self._visit_expr(node.args[0])
					return f"Math.min(...{arg})"
				args_js = ", ".join(self._visit_expr(a) for a in node.args)
				return f"Math.min({args_js})"
			if name == "max":
				if len(node.args) == 1:
					arg = self._visit_expr(node.args[0])
					return f"Math.max(...{arg})"
				args_js = ", ".join(self._visit_expr(a) for a in node.args)
				return f"Math.max({args_js})"
			if name == "sum":
				if node.args:
					return f"{self._visit_expr(node.args[0])}.reduce((a,b)=>a+b,0)"
				return "0"
			if name == "list":
				if node.args:
					return f"Array.from({self._visit_expr(node.args[0])})"
				return "[]"
			if name == "dict":
				if node.args:
					return f"Object.assign({{}}, {self._visit_expr(node.args[0])})"
				return "{}"
			if name == "super":
				return "super"
			# Python exception types -> JS Error
			if name in ("Exception", "ValueError", "TypeError", "RuntimeError", "KeyError", "IndexError", "AssertionError"):
				args_js = ", ".join(self._visit_expr(a) for a in node.args) if node.args else '""'
				return f"new Error({args_js})"
		# Method call or class construction
		args_parts = [self._visit_expr(a) for a in node.args]
		for kw in node.keywords:
			if kw.arg is None:
				args_parts.append("..." + self._visit_expr(kw.value))
			else:
				args_parts.append(f"{kw.arg}: {self._visit_expr(kw.value)}")
		args_js = ", ".join(args_parts)
		fn_js = self._visit_expr(fn)
		if isinstance(fn, ast.Name) and fn.id in self._class_names:
			return f"new {fn_js}({args_js})"
		return f"{fn_js}({args_js})"

	def _range_call(self, node: ast.Call) -> str:
		n = len(node.args)
		if n == 1:
			return f"__range({self._visit_expr(node.args[0])})"
		if n == 2:
			return f"__range({self._visit_expr(node.args[0])}, {self._visit_expr(node.args[1])})"
		if n >= 3:
			step = self._visit_expr(node.args[2])
			return f"__range({self._visit_expr(node.args[0])}, {self._visit_expr(node.args[1])}, {step})"
		return "__range(0)"

	def _attribute(self, node: ast.Attribute) -> str:
		value = self._visit_expr(node.value)
		attr = node.attr
		# Python list/dict methods -> JS equivalents
		if value == "this" and attr == "__init__":
			return "this.__init__"
		if attr == "append":
			return f"{value}.push"
		return f"{value}.{attr}"

	def _subscript(self, node: ast.Subscript) -> str:
		value = self._visit_expr(node.value)
		if isinstance(node.slice, ast.Slice):
			sl = node.slice
			lower = self._visit_expr(sl.lower) if sl.lower is not None else "undefined"
			upper = self._visit_expr(sl.upper) if sl.upper is not None else "undefined"
			step = self._visit_expr(sl.step) if sl.step is not None else ""
			if step and step != "undefined":
				return f"{value}.slice({lower}, {upper}).filter((_, i) => i % {step} === 0)"
			if lower == "undefined" and upper == "undefined":
				return f"{value}.slice()"
			return f"{value}.slice({lower}, {upper})"
		idx = self._visit_expr(node.slice)
		# Python-style negative index: use .at() so -1 means last element
		idx_node = node.slice
		if hasattr(ast, "Index") and isinstance(node.slice, ast.Index):
			idx_node = node.slice.value
		if isinstance(idx_node, ast.UnaryOp) and isinstance(idx_node.op, ast.USub):
			return f"{value}.at(-({self._visit_expr(idx_node.operand)}))"
		if isinstance(idx_node, ast.Constant) and isinstance(idx_node.value, int) and idx_node.value < 0:
			return f"{value}.at({idx_node.value})"
		return f"{value}[{idx}]"

	def _slice(self, node: ast.Slice) -> str:
		lower = self._visit_expr(node.lower) if node.lower is not None else ""
		upper = self._visit_expr(node.upper) if node.upper is not None else ""
		step = self._visit_expr(node.step) if node.step is not None else ""
		return f"{lower}, {upper}, {step}"

	def _list(self, node: ast.List) -> str:
		elts = [self._visit_expr(e) for e in node.elts]
		return "[" + ", ".join(elts) + "]"

	def _dict(self, node: ast.Dict) -> str:
		parts = []
		for k, v in zip(node.keys, node.values):
			if k is None:
				parts.append("..." + self._visit_expr(v))
			else:
				key_js = self._visit_expr(k)
				if _is_constant(k) and isinstance(_get_constant_value(k), str):
					key_val = _get_constant_value(k) if _is_constant(k) else None
					if key_val is not None and re.match(r"^[a-zA-Z_$][a-zA-Z0-9_$]*$", str(key_val)):
						parts.append(f"{key_val}: {self._visit_expr(v)}")
					else:
						parts.append(f"{key_js}: {self._visit_expr(v)}")
				else:
					parts.append(f"[{key_js}]: {self._visit_expr(v)}")
		return "{" + ", ".join(parts) + "}"

	def _tuple(self, node: ast.Tuple) -> str:
		elts = [self._visit_expr(e) for e in node.elts]
		return "[" + ", ".join(elts) + "]"

	def _lambda(self, node: ast.Lambda) -> str:
		args_js = ", ".join(a.arg for a in node.args.args)
		body_js = self._visit_expr(node.body)
		return f"({args_js}) => {body_js}"

	def _listcomp(self, node: ast.ListComp) -> str:
		# [expr for x in iter (if cond)*]
		expr = self._visit_expr(node.elt)
		gen = node.generators[0]
		iter_js = self._visit_expr(gen.iter)
		target = gen.target
		if isinstance(target, ast.Name):
			var = target.id
		else:
			var = "_x"
		if gen.ifs:
			cond = " && ".join(self._visit_expr(c) for c in gen.ifs)
			return f"(() => {{ const _r = []; for (const {var} of {iter_js}) {{ if ({cond}) _r.push({expr}); }} return _r; }})()"
		return f"(() => {{ const _r = []; for (const {var} of {iter_js}) _r.push({expr}); return _r; }})()"

	def _dictcomp(self, node: ast.DictComp) -> str:
		key_js = self._visit_expr(node.key)
		value_js = self._visit_expr(node.value)
		gen = node.generators[0]
		iter_js = self._visit_expr(gen.iter)
		target = gen.target
		var = target.id if isinstance(target, ast.Name) else "_k"
		if gen.ifs:
			cond = " && ".join(self._visit_expr(c) for c in gen.ifs)
			return f"(() => {{ const _r = {{}}; for (const {var} of {iter_js}) {{ if ({cond}) _r[{key_js}] = {value_js}; }} return _r; }})()"
		return f"(() => {{ const _r = {{}}; for (const {var} of {iter_js}) _r[{key_js}] = {value_js}; return _r; }})()"

	def _ifexp(self, node: ast.IfExp) -> str:
		test = self._visit_expr(node.test)
		body = self._visit_expr(node.body)
		orelse = self._visit_expr(node.orelse)
		return f"({test} ? {body} : {orelse})"

	def _formatted_value(self, node: ast.FormattedValue) -> str:
		return self._visit_expr(node.value)

	def _joined_str(self, node: ast.JoinedStr) -> str:
		parts = []
		for v in node.values:
			if isinstance(v, ast.Constant):
				parts.append(repr(v.value))
			elif isinstance(v, ast.FormattedValue):
				parts.append("String(" + self._visit_expr(v.value) + ")")
			else:
				parts.append("String(" + self._visit_expr(v) + ")")
		if len(parts) == 1 and not isinstance(node.values[0], ast.FormattedValue):
			return parts[0]
		return " + ".join(parts)

	# --- Statements ---

	def _collect_class_names(self, node: ast.AST) -> None:
		if isinstance(node, ast.ClassDef):
			self._class_names.add(node.name)
		for child in ast.walk(node):
			if child is not node and isinstance(child, ast.ClassDef):
				self._class_names.add(child.name)

	def visit_Module(self, node: ast.Module) -> None:
		self._scope_stack.append(set())
		for stmt in node.body:
			self._collect_class_names(stmt)
		for stmt in node.body:
			self.visit(stmt)
		self._flush()

	def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
		self._flush()
		args = []
		for a in node.args.args:
			args.append(a.arg)
		if node.args.vararg:
			args.append("..." + node.args.vararg.arg)
		for i, d in enumerate(node.args.defaults or []):
			idx = len(args) - (len(node.args.defaults or []) - i)
			if idx >= 0 and idx < len(args):
				args[idx] = args[idx] + " = " + self._expr(d)
		args_js = ", ".join(args)
		self._emit_line(f"function {node.name}({args_js}) {{")
		self.indent_level += 1
		prev = self._in_function
		self._in_function = node.name
		global_names = {n for s in node.body if isinstance(s, ast.Global) for n in s.names}
		self._global_names_stack.append(global_names)
		for s in node.body:
			self.visit(s)
		self._global_names_stack.pop()
		self.indent_level -= 1
		self._in_function = prev
		self._emit_line("}")

	def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
		self._flush()
		args = ", ".join(a.arg for a in node.args.args)
		self._emit_line(f"async function {node.name}({args}) {{")
		self.indent_level += 1
		for s in node.body:
			self.visit(s)
		self.indent_level -= 1
		self._emit_line("}")

	def visit_ClassDef(self, node: ast.ClassDef) -> None:
		self._flush()
		prev_class = self._in_class
		self._in_class = node.name
		# Find __init__ to get constructor args (exclude self)
		init_params = []
		for item in node.body:
			if isinstance(item, ast.FunctionDef) and item.name == "__init__":
				init_params = [a.arg for a in item.args.args if a.arg != "self"]
				break
		params_js = ", ".join(init_params) if init_params else ""
		self._emit_line(f"var {node.name} = function({params_js}) {{")
		self.indent_level += 1
		self._emit_line("this.__init__.apply(this, arguments);")
		self.indent_level -= 1
		self._emit_line("};")
		for item in node.body:
			if isinstance(item, ast.FunctionDef):
				self._visit_method(node.name, item)
		self._in_class = prev_class

	def _visit_method(self, class_name: str, node: ast.FunctionDef) -> None:
		# Omit 'self' in JS; 'this' is the instance
		args = [a.arg for a in node.args.args if a.arg != "self"]
		args_js = ", ".join(args)
		self._emit_line(f"{class_name}.prototype.{node.name} = function({args_js}) {{")
		self.indent_level += 1
		global_names = {n for s in node.body if isinstance(s, ast.Global) for n in s.names}
		self._global_names_stack.append(global_names)
		for s in node.body:
			self.visit(s)
		self._global_names_stack.pop()
		self.indent_level -= 1
		self._emit_line("};")

	def visit_Return(self, node: ast.Return) -> None:
		if node.value is not None:
			self._emit_line("return " + self._expr(node.value) + ";")
		else:
			self._emit_line("return;")

	def visit_Assign(self, node: ast.Assign) -> None:
		for target in node.targets:
			self._assign_target(target, self._expr(node.value))

	def _assign_target(self, target: ast.expr, value_js: str) -> None:
		def _is_global(name: str) -> bool:
			return bool(self._global_names_stack and name in self._global_names_stack[-1])
		if isinstance(target, ast.Name):
			if _is_global(target.id):
				self._emit_line(f"{target.id} = {value_js};")
			else:
				self._emit_line(f"var {target.id} = {value_js};")
		elif isinstance(target, ast.Tuple) or isinstance(target, ast.List):
			elts = target.elts
			self._emit_line(f"var _tmp = {value_js};")
			for i, e in enumerate(elts):
				if isinstance(e, ast.Name):
					if _is_global(e.id):
						self._emit_line(f"{e.id} = _tmp[{i}];")
					else:
						self._emit_line(f"var {e.id} = _tmp[{i}];")
				else:
					self._assign_target(e, f"_tmp[{i}]")
		elif isinstance(target, ast.Subscript):
			self._emit_line(f"{self._expr(target)} = {value_js};")
		elif isinstance(target, ast.Attribute):
			self._emit_line(f"{self._expr(target)} = {value_js};")
		else:
			self._emit_line(f"{self._expr(target)} = {value_js};")

	def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
		if node.value is not None:
			self._assign_target(node.target, self._expr(node.value))
		else:
			self._assign_target(node.target, "undefined")

	def visit_AugAssign(self, node: ast.AugAssign) -> None:
		op = self.BINOP_MAP.get(type(node.op), "???")
		if isinstance(node.op, ast.Pow):
			self._emit_line(f"{self._expr(node.target)} = Math.pow({self._expr(node.target)}, {self._expr(node.value)});")
		elif isinstance(node.op, ast.FloorDiv):
			self._emit_line(f"{self._expr(node.target)} = Math.floor({self._expr(node.target)} / {self._expr(node.value)});")
		else:
			self._emit_line(f"{self._expr(node.target)} {op}= {self._expr(node.value)};")

	def visit_For(self, node: ast.For) -> None:
		iter_js = self._expr(node.iter)
		target = node.target
		use_else = bool(node.orelse)
		if use_else:
			self._emit_line("var _break_flag = false;")
		if isinstance(target, ast.Name):
			self._emit_line(f"for (const {target.id} of {iter_js}) {{")
		else:
			self._emit_line(f"for (const _it of {iter_js}) {{")
			self._assign_target(target, "_it")
		self.indent_level += 1
		if use_else:
			self._emit_line("_break_flag = true;")
		for s in node.body:
			if use_else and isinstance(s, ast.Break):
				self._emit_line("_break_flag = false;")
			self.visit(s)
		self.indent_level -= 1
		if node.orelse:
			self._emit_line("}")
			self._emit_line("if (_break_flag) {")
			self.indent_level += 1
			for s in node.orelse:
				self.visit(s)
			self.indent_level -= 1
		self._emit_line("}")

	def visit_While(self, node: ast.While) -> None:
		use_else = bool(node.orelse)
		if use_else:
			self._emit_line("var _break_flag = false;")
		self._emit_line("while (" + self._expr(node.test) + ") {")
		self.indent_level += 1
		if use_else:
			self._emit_line("_break_flag = true;")
		for s in node.body:
			if use_else and isinstance(s, ast.Break):
				self._emit_line("_break_flag = false;")
			self.visit(s)
		self.indent_level -= 1
		if node.orelse:
			self._emit_line("}")
			self._emit_line("if (_break_flag) {")
			self.indent_level += 1
			for s in node.orelse:
				self.visit(s)
			self.indent_level -= 1
		self._emit_line("}")

	def visit_If(self, node: ast.If) -> None:
		self._emit_line("if (" + self._expr(node.test) + ") {")
		self.indent_level += 1
		for s in node.body:
			self.visit(s)
		self.indent_level -= 1
		if node.orelse:
			self._emit_line("} else {")
			self.indent_level += 1
			for s in node.orelse:
				self.visit(s)
			self.indent_level -= 1
		self._emit_line("}")

	def visit_Expr(self, node: ast.Expr) -> None:
		# Skip docstrings (standalone string literals)
		if _is_constant(node.value) and isinstance(
			_get_constant_value(node.value), str
		):
			return
		self._emit_line(self._expr(node.value) + ";")

	def visit_Pass(self, node: ast.Pass) -> None:
		pass

	def visit_Break(self, node: ast.Break) -> None:
		self._emit_line("break;")

	def visit_Continue(self, node: ast.Continue) -> None:
		self._emit_line("continue;")

	def visit_Global(self, node: ast.Global) -> None:
		# In JS we don't declare globals here; assignments become global if not in closure
		pass

	def visit_Nonlocal(self, node: ast.Nonlocal) -> None:
		pass

	def visit_Import(self, node: ast.Import) -> None:
		for alias in node.names:
			name = alias.asname or alias.name
			if alias.name == name:
				self._emit_line(f"// import {alias.name}")
			else:
				self._emit_line(f"// import {alias.name} as {name}")

	def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
		module = node.module or ""
		for alias in node.names:
			self._emit_line(f"// from {module} import {alias.name}")

	def visit_With(self, node: ast.With) -> None:
		for item in node.items:
			ctx = self._expr(item.context_expr)
			var = item.optional_vars
			if var:
				self._emit_line(f"const {self._expr(var)} = {ctx};")
		for s in node.body:
			self.visit(s)

	def visit_Try(self, node: ast.Try) -> None:
		self._emit_line("try {")
		self.indent_level += 1
		for s in node.body:
			self.visit(s)
		self.indent_level -= 1
		for h in node.handlers:
			if h.type is not None:
				self._emit_line("} catch (" + (h.name or "e") + ") {")
			else:
				self._emit_line("} catch (e) {")
			self.indent_level += 1
			for s in h.body:
				self.visit(s)
			self.indent_level -= 1
			self._emit_line("}")
		if node.finalbody:
			if not node.handlers:
				self._emit_line("} finally {")
			else:
				self._emit_line("finally {")
			self.indent_level += 1
			for s in node.finalbody:
				self.visit(s)
			self.indent_level -= 1
			self._emit_line("}")

	def visit_Raise(self, node: ast.Raise) -> None:
		if node.exc is not None:
			self._emit_line("throw " + self._expr(node.exc) + ";")
		else:
			self._emit_line("throw e;")

	def visit_Assert(self, node: ast.Assert) -> None:
		test = self._expr(node.test)
		msg = self._expr(node.msg) if node.msg else '"AssertionError"'
		self._emit_line(f"if (!({test})) throw new Error({msg});")

	def generic_visit(self, node: ast.AST) -> None:
		self._emit_line(f"// unsupported: {type(node).__name__}")


def _runtime_js() -> str:
	"""Minimal runtime: __range, __len, __name__ for Python-style scripts."""
	return """
var __name__ = (typeof module !== "undefined" && module && typeof require === "function" && require.main === module) ? "__main__" : undefined;
function __len(x) {
  if (x == null) return 0;
  if (typeof x.length === "number") return x.length;
  return Object.keys(x).length;
}
function __range(start, stop, step) {
  if (stop === undefined) { stop = start; start = 0; }
  step = step === undefined ? 1 : step;
  const result = [];
  if (step > 0) {
	for (let i = start; i < stop; i += step) result.push(i);
  } else {
	for (let i = start; i > stop; i += step) result.push(i);
  }
  return result;
}
"""


def transpile(
	source: str,
	*,
	include_runtime: bool = True,
	indent: str = "  ",
) -> str:
	"""
	Transpile Python source to JavaScript.

	Args:
		source: Python source code string.
		include_runtime: If True, prepend minimal runtime (e.g. __range).
		indent: Indentation string for output.

	Returns:
		JavaScript source string.
	"""
	tree = ast.parse(source)
	visitor = Py2JsVisitor(indent=indent)
	visitor.visit(tree)
	out = "\n".join(visitor._lines)
	if include_runtime:
		out = _runtime_js().strip() + "\n\n" + out
	return out