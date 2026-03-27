import os
import subprocess
from functions.get_files_info import is_valid_target
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a spcified file as a subproccess with optionally specified command line arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to executed, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Command line arguments to be added on to the execution of the specified file",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=None):
    try:
        target_is_valid, normed_target_path = is_valid_target(
            working_directory, file_path
        )
        if not target_is_valid:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(normed_target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path.split(".")[1] == "py":
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", normed_target_path]
        if args is not None:
            command.extend(args)
        result = subprocess.run(
            cwd=os.getcwd(),
            args=command,
            text=True,
            capture_output=True,
            timeout=30,
        )

        output = ""

        if not result.returncode == 0:
            output += "Process exited with code X\n"
        if not result.stdout and not result.stderr:
            output += "No output produced\n"
        else:
            output += f"STDOUT: {result.stdout}\n"
            output += f"STDERR: {result.stderr}\n"

        return output

    except Exception as e:
        return f"Error: {e}"
