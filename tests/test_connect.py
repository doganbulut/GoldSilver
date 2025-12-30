import paramiko
import sys

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")

def test_connect():
    print(f"Connecting to {HOST}...", flush=True)
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(HOST, username=USER, password=PASS, timeout=10)
        print("Connected successfully!", flush=True)
        
        # Check if venv exists and list packages
        print("Checking remote venv and dependencies...", flush=True)
        stdin, stdout, stderr = ssh.exec_command("ls -d /home/db/goldsilver/venv && /home/db/goldsilver/venv/bin/pip list")
        out = stdout.read().decode()
        err = stderr.read().decode()
        print("Output:", flush=True)
        print(out, flush=True)
        if err:
            print("Error:", err, flush=True)
        
        ssh.close()
    except Exception as e:
        print(f"Connection failed: {e}", flush=True)

if __name__ == "__main__":
    test_connect()
