#!/usr/bin/env python3
"""
Run both backend and frontend using uv
"""
import subprocess
import sys
import os
from concurrent.futures import ThreadPoolExecutor

def run_backend():
    """Run the FastAPI backend"""
    cmd = ["uv", "run", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
    subprocess.run(cmd)

def run_frontend():
    """Run the Streamlit frontend"""
    cmd = ["uv", "run", "streamlit", "run", "frontend/app.py", "--server.port=8501"]
    subprocess.run(cmd)

if __name__ == "__main__":
    print("Starting SQL Bot application with uv...")
    print("Backend will be available at: http://localhost:8000")
    print("Frontend will be available at: http://localhost:8501")
    print("Press Ctrl+C to stop both services")

    with ThreadPoolExecutor(max_workers=2) as executor:
        try:
            # Start both services in parallel
            backend_future = executor.submit(run_backend)
            frontend_future = executor.submit(run_frontend)

            # Wait for both to complete
            backend_future.result()
            frontend_future.result()

        except KeyboardInterrupt:
            print("\nShutting down services...")
            sys.exit(0)