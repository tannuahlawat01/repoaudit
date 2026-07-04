from tools.secret_scanner import run_secret_scan

fake_code = """
API_KEY = "AKIAABCDEFGHIJKLMNOP"
DB_PASSWORD = "xK9pL2vQ8mN4rT7wZ3jH"
GREETING = "hello_world_this_is_fine"
"""

findings = run_secret_scan("config.py", fake_code)
for f in findings:
    print(f.rule_id, "-", f.message)