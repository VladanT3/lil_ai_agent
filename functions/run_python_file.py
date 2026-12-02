import os
import subprocess


schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Runs a given python file with optional arguments.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the python file, relative to the working directory.",
                },
                "args": {
                    "type": "array",
                    "items": {
                        "type": "string",
                    },
                    "description": "A list of arguments to pass to the python file.",
                }
            },
            "required": ["file_path"]
        },
    },
}

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))
        is_path_valid = (os.path.commonpath([working_dir_abs, file_path_abs]) == working_dir_abs)
        if not is_path_valid:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(file_path_abs):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if file_path[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", file_path_abs]
        if args is not None:
            command.extend(args)

        result = ""
        subproc_result = subprocess.run(command, capture_output=True, timeout=30, text=True, cwd=working_dir_abs)
        if subproc_result.returncode != 0:
            result += f"Process exited with code {subproc_result.returncode}"
        elif subproc_result.stdout is None and subproc_result.stderr is None:
            result += f"No output produced"
        else:
            result += f"STDOUT: {subproc_result.stdout}\nSTDERR: {subproc_result.stderr}\n"

        return result
    except Exception as e:
        return f"Error: executing Python file: {e}"
