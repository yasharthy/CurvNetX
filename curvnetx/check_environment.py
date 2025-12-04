import subprocess
import importlib
import platform
import shutil

def check_version(lib_name, import_name=None):
    import_name = import_name or lib_name
    try:
        lib = importlib.import_module(import_name)
        version = getattr(lib, "__version__", "No __version__ attribute")
        print(f"{lib_name:15} : {version}")
    except Exception as e:
        print(f"{lib_name:15} : NOT INSTALLED ({e})")

print("\n=== PYTHON LIBRARY VERSIONS ===")
check_version("networkx")
check_version("numpy")
check_version("scipy")
check_version("cvxpy")

# # CVXPY solvers
# print("\n=== CVXPY SOLVER BACKENDS ===")
# for solver in ["ecos", "osqp", "scs"]:
#     check_version(solver)

print("\n=== SYSTEM INFORMATION ===")
print(f"Python version      : {platform.python_version()}")
print(f"OS                  : {platform.system()} {platform.release()}")
print(f"Architecture        : {platform.machine()}")

print("\n=== C++ COMPILER CHECK ===")
cpp = shutil.which("g++") or shutil.which("clang++") or shutil.which("cl")
if cpp:
    print(f"C++ compiler found  : {cpp}")
    try:
        out = subprocess.check_output([cpp, "--version"], text=True, errors="ignore")
        print(out.split("\n")[0])
    except:
        pass
else:
    print("C++ compiler        : NOT FOUND")

print("\n=== WOLFRAM ENGINE CHECK ===")
wolfram = shutil.which("wolframscript")
if wolfram:
    print(f"Wolfram executable  : {wolfram}")
    try:
        out = subprocess.check_output(["wolframscript", "-version"], text=True)
        print("Version             : ", out.strip())
    except Exception:
        print("Unable to query Wolfram version.")
else:
    print("Wolfram Engine      : NOT FOUND")

print("\n=== ALL CHECKS COMPLETE ===")
