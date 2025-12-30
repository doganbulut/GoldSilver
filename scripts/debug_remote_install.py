import paramiko

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")

def debug_install():
    print(f"Connecting to {HOST}...", flush=True)
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, username=USER, password=PASS)
    
    print("Attempting to install flask separately...", flush=True)
    # Using source venv command
    cmd = "/home/db/goldsilver/venv/bin/pip install flask"
    
    stdin, stdout, stderr = ssh.exec_command(cmd)
    
    while True:
        line = stdout.readline()
        if not line: break
        print(line, end="", flush=True)
        
    err = stderr.read().decode()
    if err:
        print("STDERR:", err, flush=True)
        
    ssh.close()

if __name__ == "__main__":
    debug_install()
