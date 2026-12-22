"""Surface Python failures in the Actions step summary."""
import runpy
import sys
import traceback

sys.argv.pop(0)
try:
    runpy.run_path(sys.argv[0],run_name='__main__')
except Exception as error:
    line = traceback.extract_tb(error.__traceback__)[-1]
    description = str(error).replace('\n',' ')[:350]
    print(f'::error::{line.filename}:{line.lineno} {type(error).__name__} {description}')
    raise
