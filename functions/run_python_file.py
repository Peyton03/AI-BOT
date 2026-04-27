import os
import subprocess
from google.genai import types # pyright: ignore[reportMissingImports]
def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))
        if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", abs_file_path]
        if args:
            command.extend(args)
        result = subprocess.run(
            command,           
            cwd=abs_working_dir,  
            capture_output=True,   
            text=True,             
            timeout=30,
        )
        completedProcess = []
        if result.returncode != 0:
            completedProcess.append(f"Process exited with code {result.returncode}")
        if result.stdout == "" and result.stderr == "":
            completedProcess.append("No output produced")
        else:
            completedProcess.append(f"STDOUT:\n{result.stdout}")
            completedProcess.append(f"STDERR:\n{result.stderr}")
        return "\n".join(completedProcess)
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Checks and runs the python files then strings them together to formulate a result",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="A path pointing to a file(in this case a py file), thats relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="the arguments meant to be passed into the functions",
                items=types.Schema(
                    type=types.Type.STRING,
                ),
            ),
        },
        required=["file_path"],
    ),
)