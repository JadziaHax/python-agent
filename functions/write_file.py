import os
from functions.get_files_info import is_valid_target
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes specified data to specified file path, overwiting any existing data if the specified file already exists",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to write content to, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING, description="File content to be written"
            ),
        },
    ),
)


def write_file(working_directory, file_path, content):
    try:
        target_is_valid, normed_file_path = is_valid_target(
            working_directory, file_path
        )
        if not target_is_valid:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(file_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        print(normed_file_path)
        os.makedirs(get_path_without_file(normed_file_path), exist_ok=True)

        with open(normed_file_path, "w") as f:
            f.write(content)

        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )

    except Exception as e:
        print(f"Error: {e}")


def get_path_without_file(file_path):
    split_path = file_path.split("/")
    return "/".join(split_path[0 : len(split_path) - 1])
