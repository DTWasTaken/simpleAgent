from functions.get_files_info import get_files_info

test_directories = [".", "pkg", "/bin", "../"]

for test_directory in test_directories:
    print(f"Result for '{test_directory}' directory:")
    print(get_files_info("calculator", test_directory))
    print("")
