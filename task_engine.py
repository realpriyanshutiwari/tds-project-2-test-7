import subprocess
import sys
import traceback
import json
import numpy as np
from typing import List

class NumpyEncoder(json.JSONEncoder):
    """Custom JSON encoder for numpy data types"""
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NumpyEncoder, self).default(obj)

async def run_python_code(code: str, libraries: List[str], folder: str = "uploads") -> dict:
    import os
    import io

    def execute_code():
        # Ensure working directory is the request folder
        #os.makedirs(folder, exist_ok=True)
        #old_cwd = os.getcwd()
        #os.chdir(folder)
        #try:
        #    exec_globals = {}
        #    exec(code, exec_globals)
        #finally:
        #    os.chdir(old_cwd)

        # Create execution environment with custom JSON handling
        exec_globals = {
            'json': json,
            'NumpyEncoder': NumpyEncoder,
            'np': np
        }
        
        # Replace any json.dump calls with custom encoder
        modified_code = code
        if 'json.dump(' in modified_code:
            modified_code = modified_code.replace(
                'json.dump(result, f, indent=2)',
                'json.dump(result, f, indent=2, cls=NumpyEncoder)'
            )
            modified_code = modified_code.replace(
                'json.dump(result, f)',
                'json.dump(result, f, cls=NumpyEncoder)'
            )
        
        exec(modified_code, exec_globals)

    # Step 1: Install all required libraries first
    for lib in libraries:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", lib])
        except Exception as install_error:
            return {"code": 0, "output":f"❌ Failed to install library '{lib}':\n{install_error}"}

    # Step 2: Execute the code after installation
    try:
        execute_code()
        return {"code": 1, "output": "✅ Code executed successfully after installing libraries."}

    except Exception as e:
        return {"code": 0, "output": f"❌ Error during code execution:\n{traceback.format_exc()}" }