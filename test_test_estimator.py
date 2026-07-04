from tools.test_estimator import run_test_estimation

# Scenario 1: source files exist, no tests at all
files_no_tests = ["main.py", "utils.py", "models.py"]
print("--- Scenario 1: No tests ---")
for f in run_test_estimation(files_no_tests):
    print(f.rule_id, "-", f.message)

# Scenario 2: tests exist but with zero assertions
files_with_tests = ["main.py", "utils.py", "test_main.py"]
empty_test_content = {"test_main.py": "def test_something():\n    pass\n"}
print("\n--- Scenario 2: Empty tests ---")
for f in run_test_estimation(files_with_tests, empty_test_content):
    print(f.rule_id, "-", f.message)