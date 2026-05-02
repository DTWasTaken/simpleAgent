from functions.run_python_file import run_python_file

test_cases = [("main.py", None), ("main.py", ["3 + 5"]), ("tests.py", None), ("../main.py", None), ("nonexistent.py", None), ("lorem.txt", None)]

for test_file, args in test_cases:
    print(f"Result for '{test_file}' execution:")
    print(run_python_file("calculator", test_file, args))
    print("")
