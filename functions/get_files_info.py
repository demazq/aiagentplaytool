import os
from google import genai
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
    

def get_files_info(working_directory, directory="."):  

    
    abs_work_dir = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(abs_work_dir, directory))


    if os.path.isdir(abs_work_dir) is False:
        return f'Error: "{abs_work_dir}" is not a directory'

    # Will be True or False
    valid_target_dir = os.path.commonpath([abs_work_dir, target_dir]) == abs_work_dir

    if valid_target_dir is False:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
    result_string = "Result for current directory:"

    for name in os.listdir(target_dir):
        full = os.path.join(target_dir, name)
        result_string = result_string +  "\n\t- " + name + ": file_size=" + str(os.path.getsize(full)) + " bytes, is_dir=" + str(os.path.isdir(full))

    return result_string