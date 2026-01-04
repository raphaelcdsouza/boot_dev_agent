import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file relative to the working directory and returns its output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Optional list of arguments to pass to the Python file",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    abs_path = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(abs_path, file_path))
    valid_target_dir = os.path.commonpath([abs_path, target_file]) == abs_path

    if not valid_target_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_file):
        return f'Error: "{file_path}" does not exist or is not a regular file'

    if '.py' not in file_path:
        return f'Error: "{file_path}" is not a Python file'

    try:
        command = ['python', target_file]

        if args != None:
            command.extend(args)

        completed_process = subprocess.run(command, capture_output=True, text=True, cwd=abs_path, timeout=30)

        output = []

        if completed_process.returncode != 0:
            output.append(f'Process exited with code {completed_process.returncode}')

        if completed_process.stdout == '' and completed_process.stderr == '':
            output.append('No output produced')

        if completed_process.stdout != '':
            output.append(f'STDOUT: {completed_process.stdout}')

        if completed_process.stderr != '':
            output.append(f'STDERR: {completed_process.stderr}')

        return '\n'.join(output)
    except Exception as e:
        return f'Error: executing Python file: {str(e)}'

