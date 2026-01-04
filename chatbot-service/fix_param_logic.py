import re

# Read file
with open('src/tools/mcp_tools.py', 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

# Three problematic isinstance lines to fix
pattern = r'(\s+)if isinstance\(task_identifier, int\):\n\s+task_id = int\(task_identifier\)\n(\s+)else:(\s+)elif isinstance\(task_identifier, str\) and task_identifier\.isdigit\(\):\n\s+task_id = int\(task_identifier\)\n(\s+)else:'

def replacement(m):
    # Get the indent
    match = m.search(r'(\s+)', m)
    indent = match.group(1) if match else ''
    
    # Replace with correct check - if it's already int, use directly; if str and has digits, convert
    return f'''{indent}if isinstance(task_identifier, int):
            task_id = task_identifier
        elif isinstance(task_identifier, str) and task_identifier.isdigit():
            task_id = int(task_identifier)
        else:'''

# Apply replacement  
fixed_content = re.sub(pattern, replacement, content)

with open('src/tools/mcp_tools.py', 'w', encoding='utf-8') as f:
    f.write(fixed_content)

print("Fixed parameter type checking logic")
