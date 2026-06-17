import sys
from utils.code_cleaner import clean_code

def run_tests():
    print("[TEST] Running Code Cleaner Utility Tests...")
    
    # ------------------ Python Test 1: Comments Only ------------------
    py_code = (
        "# Module comment\n"
        "def test_func():\n"
        "    # Inside function comment\n"
        "    x = 10  # Inline comment\n"
        "    doc = \"\"\"This is a normal string, not a docstring\"\"\"\n"
        "    \"\"\"\n"
        "    This is a multi-line docstring.\n"
        "    It should be kept when docstrings are not stripped.\n"
        "    \"\"\"\n"
        "    return x\n"
    )
    
    clean_py_no_doc, metrics_py = clean_code(py_code, "py")
    print("\n--- Python (Comments Removed) ---")
    print(clean_py_no_doc)
    print("Metrics:", metrics_py)
    
    assert "# Module comment" not in clean_py_no_doc
    assert "# Inside function comment" not in clean_py_no_doc
    assert "# Inline comment" not in clean_py_no_doc
    assert "This is a multi-line docstring" in clean_py_no_doc
    print("OK: Python comment stripping verified.")

    # ------------------ Python Test 2: Comments + Docstrings ------------------
    clean_py_doc, metrics_py_doc = clean_code(py_code, "py", remove_docstrings=True)
    print("\n--- Python (Comments & Docstrings Removed) ---")
    print(clean_py_doc)
    print("Metrics:", metrics_py_doc)
    
    assert "This is a multi-line docstring" not in clean_py_doc
    assert "This is a normal string, not a docstring" in clean_py_doc
    print("OK: Python docstring stripping verified.")

    # ------------------ JavaScript Test ------------------
    js_code = (
        "// JavaScript file comment\n"
        "const api = 'https://api.example.com'; // endpoint url (slashes inside string!)\n"
        "/* Multi-line block\n"
        "   comment here */\n"
        "function greet(name) {\n"
        "    const msg = `Hello ${name}! /* comment in template string */`;\n"
        "    return msg;\n"
        "}\n"
    )
    
    clean_js, metrics_js = clean_code(js_code, "js")
    print("\n--- JavaScript (Comments Removed) ---")
    print(clean_js)
    print("Metrics:", metrics_js)
    
    assert "// JavaScript file" not in clean_js
    assert "endpoint url" not in clean_js
    assert "Multi-line block" not in clean_js
    assert "https://api.example.com" in clean_js
    assert "/* comment in template string */" in clean_js
    print("OK: JavaScript comment stripping verified.")

    # ------------------ HTML Test ------------------
    html_code = (
        "<!-- Page header -->\n"
        "<div class=\"container\">\n"
        "    <!-- TODO: Add dynamic content -->\n"
        "    <h1>DevStatus Bot</h1>\n"
        "</div>\n"
    )
    
    clean_html, metrics_html = clean_code(html_code, "html")
    print("\n--- HTML (Comments Removed) ---")
    print(clean_html)
    print("Metrics:", metrics_html)
    
    assert "Page header" not in clean_html
    assert "TODO: Add dynamic content" not in clean_html
    assert "<h1>DevStatus Bot</h1>" in clean_html
    print("OK: HTML comment stripping verified.")

    # ------------------ Bash Test ------------------
    bash_code = (
        "#!/bin/bash\n"
        "# Setup script\n"
        "echo \"Running install # this is inside a string\"\n"
        "npm install # install packages\n"
    )
    
    clean_bash, metrics_bash = clean_code(bash_code, "sh")
    print("\n--- Bash (Comments Removed) ---")
    print(clean_bash)
    print("Metrics:", metrics_bash)
    
    assert "# Setup script" not in clean_bash
    assert "install packages" not in clean_bash
    assert "# this is inside a string" in clean_bash
    print("OK: Bash comment stripping verified.")

    print("\n[SUCCESS] All local code cleaner utility tests passed successfully!")

if __name__ == "__main__":
    run_tests()
