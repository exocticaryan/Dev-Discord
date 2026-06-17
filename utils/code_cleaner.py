import tokenize
import io

def clean_python(code: str, remove_comments: bool = True, remove_docstrings: bool = False) -> str:
    try:
        tokens = tokenize.generate_tokens(io.StringIO(code).readline)
    except Exception:
        return clean_python_fallback(code, remove_comments)
        
    token_list = list(tokens)
    to_skip = set()
    
    if remove_docstrings:
        is_start_of_line = True
        for idx, tok in enumerate(token_list):
            if tok.type in (tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT):
                is_start_of_line = True
                continue
            
            if is_start_of_line and tok.type == tokenize.STRING:
                next_idx = idx + 1
                while next_idx < len(token_list) and token_list[next_idx].type in (tokenize.NL, tokenize.COMMENT):
                    next_idx += 1
                if next_idx < len(token_list) and token_list[next_idx].type == tokenize.NEWLINE:
                    to_skip.add(idx)
                is_start_of_line = False
            elif tok.type not in (tokenize.NL, tokenize.COMMENT):
                is_start_of_line = False
                
    out = []
    last_lineno = -1
    last_col = 0
    
    for idx, tok in enumerate(token_list):
        if remove_comments and tok.type == tokenize.COMMENT:
            continue
        if idx in to_skip:
            continue
            
        start_line, start_col = tok.start
        end_line, end_col = tok.end
        
        if start_line > last_lineno:
            last_col = 0
        if start_col > last_col:
            out.append(" " * (start_col - last_col))
        out.append(tok.string)
        last_lineno = end_line
        last_col = end_col
        
    return "".join(out)

def clean_python_fallback(code: str, remove_comments: bool) -> str:
    if not remove_comments:
        return code
    return remove_hash_comments(code)

def remove_hash_comments(text: str) -> str:
    state = "NORMAL"
    out = []
    i = 0
    n = len(text)
    while i < n:
        char = text[i]
        next_char = text[i+1] if i + 1 < n else ""
        
        if state == "NORMAL":
            if char == "#":
                state = "COMMENT"
                i += 1
                continue
            elif char in ('"', "'"):
                state = "STRING"
                string_char = char
                out.append(char)
            elif char == "\\" and next_char:
                out.append(char)
                out.append(next_char)
                i += 2
                continue
            else:
                out.append(char)
        elif state == "COMMENT":
            if char == "\n":
                state = "NORMAL"
                out.append(char)
        elif state == "STRING":
            out.append(char)
            if char == "\\" and next_char:
                out.append(next_char)
                i += 2
                continue
            elif char == string_char:
                state = "NORMAL"
        i += 1
    return "".join(out)

def remove_c_style_comments(text: str) -> str:
    state = "NORMAL"
    out = []
    i = 0
    n = len(text)
    while i < n:
        char = text[i]
        next_char = text[i+1] if i + 1 < n else ""
        
        if state == "NORMAL":
            if char == "/" and next_char == "/":
                state = "LINE_COMMENT"
                i += 2
                continue
            elif char == "/" and next_char == "*":
                state = "BLOCK_COMMENT"
                i += 2
                continue
            elif char in ('"', "'"):
                state = "STRING"
                string_char = char
                out.append(char)
            elif char == "`":
                state = "TEMPLATE_LITERAL"
                out.append(char)
            else:
                out.append(char)
        elif state == "LINE_COMMENT":
            if char == "\n":
                state = "NORMAL"
                out.append(char)
        elif state == "BLOCK_COMMENT":
            if char == "*" and next_char == "/":
                state = "NORMAL"
                i += 2
                continue
        elif state == "STRING":
            out.append(char)
            if char == "\\" and next_char:
                out.append(next_char)
                i += 2
                continue
            elif char == string_char:
                state = "NORMAL"
        elif state == "TEMPLATE_LITERAL":
            out.append(char)
            if char == "\\" and next_char:
                out.append(next_char)
                i += 2
                continue
            elif char == "`":
                state = "NORMAL"
        i += 1
    return "".join(out)

def remove_html_comments(text: str) -> str:
    state = "NORMAL"
    out = []
    i = 0
    n = len(text)
    while i < n:
        char = text[i]
        
        if state == "NORMAL":
            if text[i:i+4] == "<!--":
                state = "COMMENT"
                i += 4
                continue
            else:
                out.append(char)
        elif state == "COMMENT":
            if text[i:i+3] == "-->":
                state = "NORMAL"
                i += 3
                continue
        i += 1
    return "".join(out)

def clean_code(code: str, file_type: str, remove_docstrings: bool = False) -> tuple[str, dict]:
    file_type = file_type.lower().strip().lstrip('.')
    
    if file_type in ('py', 'python'):
        cleaned = clean_python(code, remove_comments=True, remove_docstrings=remove_docstrings)
    elif file_type in ('js', 'ts', 'jsx', 'tsx', 'javascript', 'typescript', 'c', 'cpp', 'cc', 'h', 'hpp', 'java', 'go', 'rs', 'rust', 'css'):
        cleaned = remove_c_style_comments(code)
    elif file_type in ('html', 'htm', 'xml'):
        cleaned = remove_html_comments(code)
    elif file_type in ('sh', 'bash', 'yaml', 'yml', 'toml', 'ini', 'properties'):
        cleaned = remove_hash_comments(code)
    else:
        cleaned = code
        
    lines = cleaned.splitlines()
    collapsed_lines = []
    consecutive_empty = 0
    for line in lines:
        if not line.strip():
            consecutive_empty += 1
            if consecutive_empty <= 1:
                collapsed_lines.append(line)
        else:
            consecutive_empty = 0
            collapsed_lines.append(line)
            
    cleaned_final = "\n".join(collapsed_lines)
    
    orig_lines = code.splitlines()
    final_lines = cleaned_final.splitlines()
    
    orig_chars = len(code)
    final_chars = len(cleaned_final)
    chars_saved = orig_chars - final_chars
    savings_pct = (chars_saved / orig_chars * 100) if orig_chars > 0 else 0
    
    metrics = {
        "original_lines": len(orig_lines),
        "clean_lines": len(final_lines),
        "lines_removed": len(orig_lines) - len(final_lines),
        "original_size": orig_chars,
        "clean_size": final_chars,
        "bytes_saved": chars_saved,
        "savings_pct": round(savings_pct, 1)
    }
    
    return cleaned_final, metrics
