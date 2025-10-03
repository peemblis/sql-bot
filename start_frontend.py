#!/usr/bin/env python3
"""
Start the Streamlit frontend
"""
import subprocess
import sys
import os

if __name__ == "__main__":
    # Use uv to run streamlit
    cmd = ["uv", "run", "streamlit", "run", "frontend/app.py", "--server.port=8501"]
    subprocess.run(cmd)