import os
import config
from google import genai
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
        name="get_file_content",
        description="Lists file content specified directory relative to the working directory, providing file content",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "file_path": types.Schema(
                    type=types.Type.STRING,
                    description="Path to file, from which to read, relative to the working directory (default is the working directory itself)",
                ),
            },
        ),
    )

def get_file_content(working_directory, file_path):
    try:
        abs_work_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_work_dir, file_path))

        # Will be True or False
        valid_target_dir = os.path.commonpath([abs_work_dir, target_file]) == abs_work_dir

        if valid_target_dir is False:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if os.path.isfile(target_file) is False:
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        data = None
        with open(target_file, "r") as f:
            data = f.read(config.MAX_CHARS_READ)
            if f.read(1):
                data += f'\n[...File "{file_path}" truncated at {config.MAX_CHARS_READ} characters]'

        

        return data
    except Exception as e:
        return f"Error: {e}"

    