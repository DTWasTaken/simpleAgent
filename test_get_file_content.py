from functions.get_file_content import get_file_content

print(len(get_file_content("calculator", "lorem.txt")))

test_files = ["main.py", "pkg/calculator.py", "/bin/cat", "pkg/does_not_exist.py"]

for test_file in test_files:
    print(f"Result for '{test_file}' file:")
    print(get_file_content("calculator", test_file))
    print("")
