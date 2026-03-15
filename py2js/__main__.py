'''CLI entry point for py2js.'''

import argparse
import sys
from pathlib import Path

from py2js import transpile


def main() -> int:
	parser = argparse.ArgumentParser(
		description='Transpile Python to optimized JavaScript (inspired by PythonJS/Rusthon).'
	)
	parser.add_argument(
		'input',
		nargs='?',
		type=Path,
		default=None,
		help='Input .py file (default: stdin)',
	)
	parser.add_argument(
		'-o', '--output',
		type=Path,
		default=None,
		help='Output .js file (default: stdout)',
	)
	parser.add_argument(
		'--no-runtime',
		action='store_true',
		help='Do not include __range runtime helper',
	)
	parser.add_argument(
		'--indent',
		default='  ',
		metavar='STR',
		help='Indentation string (default: two spaces)',
	)
	args = parser.parse_args()

	if args.input is not None:
		source = args.input.read_text(encoding='utf-8')
	else:
		source = sys.stdin.read()

	try:
		js = transpile(
			source,
			include_runtime=not args.no_runtime,
			indent=args.indent,
		)
	except SyntaxError as e:
		print(f'SyntaxError: {e}', file=sys.stderr)
		return 1

	if args.output is not None:
		args.output.write_text(js, encoding='utf-8')
	else:
		print(js)

	return 0


if __name__ == '__main__':
	sys.exit(main())