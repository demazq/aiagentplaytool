import os, subprocess
from google import genai
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
        name="run_python_file",
        description=(
                "Execute a Python (.py) file located in the working directory or its subdirectories. "
                "Use this function when you need to run a script and optionally pass command-line arguments.\n\n"

                "Arguments:\n"
                "- file_path (string, required): Relative path to the Python file to execute. "
                "Do not use absolute paths. The path must stay within the working directory.\n"
                
                "- args (list of strings, optional): Command-line arguments to pass to the script. "
                "Each argument must be a separate string, in the exact order they should appear. "
                "Do NOT include 'python' or the file name.\n\n"

                "Examples:\n"
                "- file_path='script.py', args=[]\n"
                "- file_path='scripts/run.py', args=['--input', 'data.txt', '--verbose']\n\n"

                "Behavior:\n"
                "- Runs the specified Python file with the provided arguments.\n"
                "- Returns the standard output (stdout) and any errors (stderr).\n"
                "- If the file does not exist or fails to execute, an error is returned."
            ),
            parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "file_path": types.Schema(
                    type=types.Type.STRING,
                    description="path to file, which you need to run, relative to the working directory (default is the working directory itself)",
                ),
                "args": types.Schema(
                    type=types.Type.ARRAY,
                    description="args for running a file",
                    items=types.Schema(
                        type=types.Type.STRING,
                        description="argumetn for running a file, not required",
                    ),
                ),
            },
            required=["file_path"],
        ),
    )

def run_python_file(working_directory, file_path, args=None):
    try:
        abs_work_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_work_dir, file_path))

        valid_target_dir = os.path.commonpath([abs_work_dir, target_file]) == abs_work_dir
        
        if valid_target_dir is False:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
       
        if os.path.isfile(target_file) is False:
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if target_file.endswith(".py") is False:
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_file]
        if args is not None:
            for arg in args:
                command.append(arg)
        
        sub_pr = subprocess.run(
            command,
            cwd=abs_work_dir,
            capture_output=True,
            text=True,
            timeout=30
        )
        result = ""        
        return_code = sub_pr.returncode
        std_out = sub_pr.stdout
        std_err = sub_pr.stderr

        if return_code != 0: result = result + f"Process exited with code {return_code}\n"
        if std_out is None and std_err is None:
            result = result + "No output produced\n"
        else:
            if std_out is not None:
                result = result + f"STDOUT:{std_out}\n"
            if std_err is not None:
                result = result + f"STDERR:{std_err}\n"
        
        return result
    except Exception as e:
        return f"Error: executing Python file: {e}"
