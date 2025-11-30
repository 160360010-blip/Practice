import ast
import operator
import math
import sys

# Safe evaluator: only allow numeric literals and arithmetic operators
_ALLOWED_OPERATORS = {
	ast.Add: operator.add,
	ast.Sub: operator.sub,
	ast.Mult: operator.mul,
	ast.Div: operator.truediv,
	ast.Pow: operator.pow,
	ast.Mod: operator.mod,
	ast.FloorDiv: operator.floordiv,
}
_ALLOWED_UNARY = {
	ast.UAdd: operator.pos,
	ast.USub: operator.neg,
}

def _eval_node(node):
	# Expression wrapper
	if isinstance(node, ast.Expression):
		return _eval_node(node.body)
	# Binary operations
	if isinstance(node, ast.BinOp):
		op_type = type(node.op)
		if op_type not in _ALLOWED_OPERATORS:
			raise ValueError(f"Operator {op_type.__name__} not allowed")
		left = _eval_node(node.left)
		right = _eval_node(node.right)
		return _ALLOWED_OPERATORS[op_type](left, right)
	# Unary operations
	if isinstance(node, ast.UnaryOp):
		op_type = type(node.op)
		if op_type not in _ALLOWED_UNARY:
			raise ValueError(f"Unary operator {op_type.__name__} not allowed")
		operand = _eval_node(node.operand)
		return _ALLOWED_UNARY[op_type](operand)
	# Numbers (Python 3.8+: ast.Constant)
	if isinstance(node, ast.Num):
		return node.n
	if hasattr(ast, "Constant") and isinstance(node, ast.Constant):
		if isinstance(node.value, (int, float)):
			return node.value
	# Names: allow a few math constants
	if isinstance(node, ast.Name):
		if node.id == 'pi':
			return math.pi
		if node.id == 'e':
			return math.e
	# Function calls: support sqrt and abs safely
	if isinstance(node, ast.Call):
		if isinstance(node.func, ast.Name):
			func = node.func.id
			if func == 'sqrt' and len(node.args) == 1:
				return math.sqrt(_eval_node(node.args[0]))
			if func == 'abs' and len(node.args) == 1:
				return abs(_eval_node(node.args[0]))
		raise ValueError("Function calls not allowed except sqrt(x) or abs(x)")
	raise ValueError(f"Unsupported expression: {ast.dump(node)}")

def evaluate_expr(expr):
	"""Parse and evaluate a safe arithmetic expression string."""
	try:
		parsed = ast.parse(expr, mode='eval')
		return _eval_node(parsed)
	except ZeroDivisionError:
		raise
	except Exception as e:
		raise ValueError(f"Invalid expression: {e}")

def print_help():
	print("Simple calculator. Enter arithmetic expressions, or commands:")
	print("  help        Show this message")
	print("  history     Show previous calculations")
	print("  mem         Show memory value")
	print("  mem+        Add last result to memory")
	print("  mem-        Subtract last result from memory")
	print("  memc        Clear memory")
	print("  quit/exit   Exit")
	print("Notes: supports + - * / // % **, unary +/-, sqrt(x), abs(x), constants pi and e")

def repl():
	history = []
	memory = 0.0
	last_result = None

	print("Calculator (type 'help' for commands). Ctrl-D or 'quit' to exit.")
	while True:
		try:
			raw = input(">>> ").strip()
		except EOFError:
			print()
			break
		if not raw:
			continue
		cmd = raw.lower()
		if cmd in ("quit", "exit"):
			break
		if cmd == "help":
			print_help()
			continue
		if cmd == "history":
			if not history:
				print("(no history)")
			else:
				for i, (expr, res) in enumerate(history, 1):
					print(f"{i}: {expr} = {res}")
			continue
		if cmd == "mem":
			print(f"memory = {memory}")
			continue
		if cmd == "memc":
			memory = 0.0
			print("memory cleared")
			continue
		if cmd == "mem+":
			if last_result is None:
				print("no last result to add")
			else:
				memory += last_result
				print(f"memory = {memory}")
			continue
		if cmd == "mem-":
			if last_result is None:
				print("no last result to subtract")
			else:
				memory -= last_result
				print(f"memory = {memory}")
			continue

		# Allow using 'ans' and 'mem' in expressions by simple replacement
		expr = raw.replace("ans", str(last_result) if last_result is not None else "0")
		expr = expr.replace("mem", str(memory))
		try:
			res = evaluate_expr(expr)
		except ZeroDivisionError:
			print("Error: division by zero")
			continue
		except ValueError as e:
			print(f"Error: {e}")
			continue
		# Normalize ints when possible
		if isinstance(res, float) and res.is_integer():
			res = int(res)
		print(res)
		history.append((raw, res))
		last_result = float(res)

if __name__ == "__main__":
	try:
		repl()
	except KeyboardInterrupt:
		print("\nExiting.")
		sys.exit(0)