import paramiko
import os
import sys

# Config
# Get from Env or Input
def get_config():
    host = os.getenv("PI_HOST") or input("Enter Raspberry Pi IP: ")
    user = os.getenv("PI_USER") or input("Enter SSH User (default: pi): ") or "pi"
    password = os.getenv("PI_PASS") or input(f"Enter SSH Password for {user}: ")
    return host, user, password

HOST, USER, PASS = get_config()
REMOTE_PATH = "/home/db/goldsilver"

def create_remote_dir(sftp, remote_dir):
    try:
        sftp.chdir(remote_dir)
    except IOError:
        try:
            sftp.mkdir(remote_dir)
        except IOError:
             pass

def upload_files():
    print(f"Connecting to {HOST}...", flush=True)
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, username=USER, password=PASS)
    
    sftp = ssh.open_sftp()
    
    print(f"Creating remote directory: {REMOTE_PATH}", flush=True)
    create_remote_dir(sftp, REMOTE_PATH)
    
    files = [
        "requirements.txt",
        "deploy_pi.sh",
        "web_app.py",
        "monitor_core.py",
        "price_monitor.py",
        "database.py",
        "telegram_bot.py",
        "README_PI.md",
        "goldsilver.service"
    ]
    
    dirs = ["templates", "static", "sounds"]
    
    print("Uploading files...", flush=True)
    for f in files:
        local_path = f
        remote_file = f"{REMOTE_PATH}/{f}"
        if os.path.exists(local_path):
            print(f"  Uploading {f} -> {remote_file}", flush=True)
            sftp.put(local_path, remote_file)
        else:
            print(f"  Skipping {f} (Not found)", flush=True)

    print("Uploading directories...", flush=True)
    def put_dir(source, target):
        for item in os.listdir(source):
            s_item = os.path.join(source, item)
            t_item = f"{target}/{item}"
            if os.path.isdir(s_item):
                try: sftp.mkdir(t_item)
                except: pass
                put_dir(s_item, t_item)
            else:
                sftp.put(s_item, t_item)
                
    for d in dirs:
        if os.path.exists(d):
            print(f"  Uploading dir {d}...", flush=True)
            remote_d = f"{REMOTE_PATH}/{d}"
            try: sftp.mkdir(remote_d)
            except: pass
            put_dir(d, remote_d)

    sftp.close()
    
    print("Executing deployment script remotely...", flush=True)
    cmd = f"cd {REMOTE_PATH} && chmod +x deploy_pi.sh && ./deploy_pi.sh"
    print(f"Running: {cmd}", flush=True)
    
    stdin, stdout, stderr = ssh.exec_command(cmd, get_pty=True)
    
    # Read output line by line
    while True:
        try:
            line = stdout.readline()
            if not line:
                break
            print(line, end="", flush=True)
            
            # Auto-fill password if needed
            if "password for" in line.lower():
                print(f"Sent password...", flush=True)
                stdin.write(PASS + "\n")
                stdin.flush()
        except Exception:
            break

    print("\nRemote execution finished.", flush=True)
    ssh.close()

if __name__ == "__main__":
    upload_files()
