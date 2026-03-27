import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)


def is_valid_target(working_directory, item):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, item))
    return (
        os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs,
        target_dir,
    )


def get_files_info(working_directory, directory="."):
    try:
        target_is_valid, target_dir = is_valid_target(working_directory, directory)
        if not target_is_valid:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        result_string = "Result for current directory:"
        for item in os.listdir(target_dir):
            item_path = os.path.join(target_dir, item)
            result_string += f"\n  - {item}: file_size={os.path.getsize(item_path)}, is_dir={os.path.isdir(item)}"
        return result_string
    except Exception as e:
        print(f"Error: {e}")
