import paramiko

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")

def install_service_manually():
    print(f"Connecting to {HOST}...", flush=True)
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(HOST, username=USER, password=PASS, timeout=10)
        
        print("Copying service file...", flush=True)
        # Assuming goldsilver.service was uploaded to /home/db/goldsilver/
        cmd = "sudo cp /home/db/goldsilver/goldsilver.service /etc/systemd/system/"
        ssh.exec_command(cmd)
        
        print("Reloading Daemon...", flush=True)
        ssh.exec_command("sudo systemctl daemon-reload")
        
        print("Enabling Service...", flush=True)
        ssh.exec_command("sudo systemctl enable goldsilver.service")
        
        print("Restarting Service...", flush=True)
        ssh.exec_command("sudo systemctl restart goldsilver.service")
        
        print("Checking Status...", flush=True)
        stdin, stdout, stderr = ssh.exec_command("sudo systemctl show -p ActiveState goldsilver.service")
        out = stdout.read().decode('utf-8', errors='ignore').strip()
        print(f"Service State: {out}", flush=True)
        
        if "active (running)" in out:
             print("STATUS: ACTIVE_RUNNING", flush=True)
        else:
             # Encode to ascii to remove fancy chars then decode back
             safe_out = out[:100].encode('ascii', errors='ignore').decode('ascii')
             print("STATUS: " + safe_out.replace('\n', ' '), flush=True)
        
        ssh.close()
    except Exception as e:
        print(f"Error: {e}", flush=True)

if __name__ == "__main__":
    install_service_manually()
