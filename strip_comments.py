import os
import glob
import tokenize
import ast

def remove_comments_and_docstrings(source_path):
    with open(source_path, 'r', encoding='utf-8') as f:
        source = f.read()

    try:
        parsed = ast.parse(source)
    except SyntaxError:
        return # Skip files that don't parse

    # Find docstrings using AST
    docstrings = []
    for node in ast.walk(parsed):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            if ast.get_docstring(node):
                # The first statement is an Expr containing a Str
                expr = node.body[0]
                if isinstance(expr, ast.Expr) and isinstance(expr.value, ast.Constant) and isinstance(expr.value.value, str):
                    docstrings.append((expr.lineno, expr.end_lineno))

    def is_docstring(start, end):
        for s, e in docstrings:
            if s <= start <= e or s <= end <= e:
                return True
        return False

    with open(source_path, 'rb') as f:
        tokens = list(tokenize.tokenize(f.readline))
    
    out = []
    last_lineno = 1
    last_col = 0
    
    for tok in tokens:
        token_type = tok.exact_type
        token_string = tok.string
        start_line, start_col = tok.start
        end_line, end_col = tok.end
        
        if token_type == tokenize.ENCODING:
            continue
            
        if start_line > last_lineno:
            last_col = 0
        if start_col > last_col:
            out.append(" " * (start_col - last_col))
            
        if token_type == tokenize.COMMENT:
            pass # Remove comment
        elif token_type == tokenize.STRING and is_docstring(start_line, end_line):
            pass # Remove docstring
        else:
            out.append(token_string)
            
        last_col = end_col
        last_lineno = end_line
        
    # Re-write the file
    res = "".join(out)
    # clean up empty lines caused by removal
    res = "\n".join([line for line in res.split("\n") if line.strip() != ""])
    with open(source_path, 'w', encoding='utf-8') as f:
        f.write(res)

for root, _, files in os.walk('.'):
    if 'venv' in root or '.venv' in root or '__pycache__' in root:
        continue
    for f in files:
        if f.endswith('.py') and f != 'strip_comments.py':
            filepath = os.path.join(root, f)
            print(f"Stripping {filepath}")
            remove_comments_and_docstrings(filepath)

print("Done stripping Python files.")
