import subprocess
import os
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a specified python file with optional arguments relative to the working directory, returning the standard out and standard error streams",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the python file to run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional array of arguments to pass to the python file",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="string arguments to pass to the python file",
                ),
            ),
        },
        required=["file_path"],
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_abs_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_abs_path, file_path))
        target_is_valid = os.path.commonpath([working_abs_path, target_file]) == working_abs_path

        if not target_is_valid:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]

        if args:
            command.extend(args)

        result = subprocess.run(command, cwd=working_directory, capture_output=True, text=True, timeout=30)

        return_string = ''

        if result.returncode != 0:
            return_string += f"Process exited with code {result.returncode}\n"

        if (len(result.stdout) < 1
            and len(result.stderr) < 1):
            return_string += "No output produced"
        else:
            return_string += f"STDOUT: {result.stdout}\n"
            return_string += f"STDERR: {result.stderr}"

        return return_string

    except Exception as e:
        return f"Error: executing Python file: {e}"
