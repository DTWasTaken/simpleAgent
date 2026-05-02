from constants import MAX_FILE_READ_CHARS
import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads content of a specified file relative to the working directory, returning the text inside",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read from, relative to the working directory",
            ),
        },
        required=["file_path"],
    ),
)

def get_file_content(working_directory, file_path):
    try:
        working_abs_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_abs_path, file_path))
        target_is_valid = os.path.commonpath([working_abs_path, target_file]) == working_abs_path

        if not target_is_valid:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_file, "r") as f:
            file_content = f.read(MAX_FILE_READ_CHARS)

            if f.read(1):
                file_content += f'[...File "{file_path}" truncated at {MAX_FILE_READ_CHARS} characters]'


    except Exception as e:
        return f"Error: {e}"

    return file_content
