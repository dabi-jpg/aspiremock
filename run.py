import subprocess
import time
import os
import sys

if __name__ == "__main__":
    # Ensure current directory is in PYTHONPATH so absolute imports like `from backend...` work
    env = os.environ.copy()
    env["PYTHONPATH"] = os.path.abspath(os.path.dirname(__file__))

    print("Starting FastAPI backend...")
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--port", "8000"],
        env=env
    )
    
    time.sleep(2) # Give backend time to start
    
    print("Starting NiceGUI frontend...")
    frontend_proc = subprocess.Popen(
        [sys.executable, "frontend/main.py"],
        env=env
    )
    
    try:
        backend_proc.wait()
        frontend_proc.wait()
    except KeyboardInterrupt:
        print("Shutting down...")
        backend_proc.terminate()
        frontend_proc.terminate()
