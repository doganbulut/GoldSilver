
import paramiko
import os
import sys
import time

# Config
# Config
def get_credential(name, prompt, default=None):
    val = os.getenv(name)
    if val: return val
    if default:
        user_val = input(f"{prompt} (default: {default}): ")
        return user_val if user_val else default
    return input(f"{prompt}: ")

HOST = get_credential("PI_HOST", "Enter Pi IP")
USER = get_credential("PI_USER", "Enter SSH User", "pi")
PASS = get_credential("PI_PASS", "Enter SSH Password")
REMOTE_PATH = "/home/db/goldsilver"
AUTH_TOKEN = get_credential("NGROK_TOKEN", "Enter Ngrok Auth Token")

def install_remote_ngrok():
    print(f"Connecting to {HOST}...", flush=True)
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(HOST, username=USER, password=PASS)
        sftp = ssh.open_sftp()
        
        # 1. Upload Script
        local_script = "install_ngrok.sh"
        remote_script = f"{REMOTE_PATH}/install_ngrok.sh"
        
        print(f"Uploading {local_script}...", flush=True)
        sftp.put(local_script, remote_script)
        sftp.close()
        
        # 2. Execute Script with Token
        print("Executing installation script (This may take a minute)...", flush=True)
        
        # Make executable
        ssh.exec_command(f"chmod +x {remote_script}")
        
        # Run with sudo (piping password) and Token
        # We assume USER has sudo rights.
        # -S reads pass from stdin
        cmd = f"echo {PASS} | sudo -S {remote_script} {AUTH_TOKEN}"
        
        stdin, stdout, stderr = ssh.exec_command(cmd, get_pty=True)
        
        # Stream output
        while True:
            line = stdout.readline()
            if not line: break
            print(line, end="")
            
        print("\nInstallation Command Finished.")
        
        # 3. Check Service Status
        print("\nChecking Service Status...")
        stdin, stdout, stderr = ssh.exec_command("systemctl status ngrok")
        print(stdout.read().decode())
        
        ssh.close()
        print("\nDONE! You can now access your Pi from:")
        print("Done! If you configured a static domain, access it via that domain.")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    install_remote_ngrok()
