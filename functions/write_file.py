import os
from google import genai
from google.genai import types

schema_write_file = types.FunctionDeclaration(
        name="write_file",
        description="writes content to specified file relative to the working directory, providing file content",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "file_path": types.Schema(
                    type=types.Type.STRING,
                    description="Path to file, to which to write, relative to the working directory (default is the working directory itself)",
                ),
                "content": types.Schema(
                    type=types.Type.STRING,
                    description="content which should be wrote to the file",
                ),
            },
        ),
    )

def write_file(working_directory, file_path, content):
    try:
        abs_work_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_work_dir, file_path))

        valid_target_dir = os.path.commonpath([abs_work_dir, target_file]) == abs_work_dir
        
        if valid_target_dir is False:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
       
        if os.path.isdir(target_file) is True:
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        
        wrote_len = 0
        with open(target_file, "w") as f:
            wrote_len = f.write(content)
            
        return f'Successfully wrote to "{file_path}" ({wrote_len} characters written)'        
    except Exception as e:
        return f"Error: {e}"