# Module 02 — Linux Fundamentals

## Learning Objectives
- Navigate the Linux file system confidently
- Master essential Linux commands
- Understand file permissions and ownership
- Write basic shell scripts
- Manage processes and services

> **Why Linux?** Over 90% of servers run Linux. Every DevOps tool you'll use runs on or interacts with Linux.

---

## 2.1 Getting Started with Linux

### Setting Up Your Linux Environment
As a Windows user, you have several options:

1. **WSL2 (Recommended)** — Windows Subsystem for Linux
   ```bash
   # Open PowerShell as Admin
   wsl --install
   # This installs Ubuntu by default
   # Restart your computer
   # Open "Ubuntu" from Start menu
   ```

2. **VirtualBox + Ubuntu** — Full VM experience
3. **Docker** — Run a Linux container (we'll cover this in Module 5)
4. **Cloud VM** — Spin up an EC2 instance (Module 10)

---

## 2.2 Linux File System Structure

```
/                   ← Root of everything
├── /home           ← User home directories (/home/yourname)
├── /root           ← Root user's home directory
├── /etc            ← Configuration files (like .env for the whole system)
├── /var            ← Variable data (logs, databases, mail)
│   ├── /var/log    ← System logs
│   └── /var/www    ← Web server files
├── /tmp            ← Temporary files (cleared on reboot)
├── /usr            ← User programs and utilities
│   ├── /usr/bin    ← User command binaries
│   └── /usr/local  ← Locally installed software
├── /bin            ← Essential command binaries
├── /sbin           ← System binaries (admin commands)
├── /opt            ← Optional/third-party software
├── /dev            ← Device files
├── /proc           ← Process information (virtual filesystem)
└── /mnt, /media    ← Mount points for drives
```

### MERN Analogy:
- `/etc` is like your `.env` files — configuration
- `/var/log` is like your `console.log` outputs — but for the whole system
- `/home/you` is like your project's root folder

---

## 2.3 Essential Commands

### Navigation
```bash
pwd                     # Print working directory (where am I?)
ls                      # List files
ls -la                  # List all files with details (including hidden)
ls -lh                  # Human-readable file sizes
cd /path/to/dir         # Change directory
cd ~                    # Go to home directory
cd ..                   # Go up one level
cd -                    # Go back to previous directory
```

### File Operations
```bash
# Create
touch file.txt          # Create empty file
mkdir mydir             # Create directory
mkdir -p a/b/c          # Create nested directories

# Copy
cp file.txt backup.txt           # Copy file
cp -r dir1 dir2                  # Copy directory recursively

# Move / Rename
mv old.txt new.txt               # Rename
mv file.txt /another/path/      # Move

# Delete
rm file.txt             # Delete file
rm -r directory/        # Delete directory recursively
rm -rf directory/       # Force delete (BE CAREFUL!)

# View
cat file.txt            # Print entire file
less file.txt           # View with pagination (q to quit)
head -n 20 file.txt     # First 20 lines
tail -n 20 file.txt     # Last 20 lines
tail -f logfile.log     # Follow log file in real-time (like nodemon for logs)
```

### Searching
```bash
# Find files
find /path -name "*.js"              # Find all .js files
find /path -type d -name "node_*"    # Find directories named node_*
find /path -mtime -7                 # Files modified in last 7 days

# Search inside files
grep "error" logfile.txt             # Find "error" in file
grep -r "TODO" ./src                 # Recursive search in directory
grep -i "error" file.txt             # Case-insensitive
grep -n "pattern" file.txt           # Show line numbers
grep -c "error" file.txt             # Count matches
```

### Text Processing
```bash
# Pipe and redirect
cat file.txt | grep "error"          # Pipe output to grep
echo "hello" > file.txt              # Write (overwrite) to file
echo "world" >> file.txt             # Append to file
command 2> errors.log                # Redirect errors to file
command > output.log 2>&1            # Redirect all output to file

# Useful text tools
wc -l file.txt                       # Count lines
sort file.txt                        # Sort lines
uniq                                 # Remove duplicates (after sort)
cut -d',' -f1,3 data.csv            # Extract columns from CSV
awk '{print $1}' file.txt           # Print first column
sed 's/old/new/g' file.txt          # Replace text
```

---

## 2.4 File Permissions

### Understanding Permission Notation
```
-rwxr-xr--  1  user  group  4096  Mar 28 10:00  file.txt
│├──┤├──┤├──┤
│ │   │   │
│ │   │   └── Others: read only (r--)
│ │   └────── Group: read + execute (r-x)
│ └────────── Owner: read + write + execute (rwx)
└──────────── Type: - = file, d = directory, l = link
```

### Permission Values
```
r (read)    = 4
w (write)   = 2
x (execute) = 1

Common combinations:
rwx = 7 (4+2+1)    — full access
rw- = 6 (4+2)      — read and write
r-x = 5 (4+1)      — read and execute
r-- = 4             — read only
--- = 0             — no access
```

### Changing Permissions
```bash
chmod 755 script.sh        # Owner: rwx, Group: r-x, Others: r-x
chmod 644 config.txt       # Owner: rw-, Group: r--, Others: r--
chmod +x script.sh         # Add execute permission
chmod -w file.txt          # Remove write permission
chmod u+x,g+r file.txt    # User +execute, Group +read

# Change ownership
chown user:group file.txt  # Change owner and group
chown -R user:group dir/   # Recursive
```

### MERN Analogy:
Think of permissions like your Express middleware:
- **Owner** = admin user (full access)
- **Group** = team members (limited access)
- **Others** = public users (read-only or no access)

---

## 2.5 Users and Groups

```bash
# User management
whoami                     # Current user
id                         # User ID and groups
sudo command               # Run as superuser
su - username              # Switch user

useradd -m newuser         # Create user with home directory
passwd newuser             # Set password
userdel -r olduser         # Delete user and home directory

# Group management
groupadd devops            # Create group
usermod -aG devops user    # Add user to group
groups username            # List user's groups
```

---

## 2.6 Process Management

```bash
# View processes
ps aux                     # All running processes
ps aux | grep node         # Find Node.js processes
top                        # Real-time process monitor
htop                       # Better process monitor (install it)

# Manage processes
kill PID                   # Graceful kill
kill -9 PID                # Force kill
killall node               # Kill all node processes

# Background processes
command &                  # Run in background
nohup command &            # Run even after terminal closes
jobs                       # List background jobs
fg %1                      # Bring job 1 to foreground
```

---

## 2.7 Package Management

### Ubuntu/Debian (apt)
```bash
sudo apt update                    # Update package list
sudo apt upgrade                   # Upgrade installed packages
sudo apt install nginx             # Install a package
sudo apt remove nginx              # Remove a package
apt search keyword                 # Search for packages
```

### CentOS/RHEL (yum/dnf)
```bash
sudo yum update                    # Update packages
sudo yum install nginx             # Install a package
sudo dnf install nginx             # Modern alternative to yum
```

### MERN Analogy:
`apt` is to Linux what `npm` is to Node.js — a package manager.

---

## 2.8 System Services (systemd)

```bash
# Managing services (like your MERN app in production)
sudo systemctl start nginx         # Start service
sudo systemctl stop nginx          # Stop service
sudo systemctl restart nginx       # Restart service
sudo systemctl status nginx        # Check status
sudo systemctl enable nginx        # Start on boot
sudo systemctl disable nginx       # Don't start on boot

# View logs
journalctl -u nginx                # Logs for a service
journalctl -u nginx -f             # Follow logs (like tail -f)
journalctl --since "1 hour ago"    # Recent logs
```

---

## 2.9 Networking Commands

```bash
ip addr show                       # Show IP addresses
ping google.com                    # Test connectivity
curl http://example.com            # Make HTTP request (like Postman)
curl -X POST -d '{"key":"val"}' \
  -H "Content-Type: application/json" \
  http://api.example.com           # POST request with JSON
wget https://example.com/file.zip  # Download file
ss -tulnp                          # Show listening ports
netstat -tulnp                     # Alternative to ss
```

---

## 2.10 Shell Scripting Basics

### Your First Script
```bash
#!/bin/bash
# my-first-script.sh

echo "Hello, DevOps!"
echo "Current date: $(date)"
echo "Current user: $(whoami)"
echo "Current directory: $(pwd)"
```

```bash
chmod +x my-first-script.sh
./my-first-script.sh
```

### Variables and Input
```bash
#!/bin/bash

# Variables
NAME="DevOps Engineer"
echo "I want to be a $NAME"

# User input
read -p "Enter your name: " USER_NAME
echo "Hello, $USER_NAME!"

# Command substitution
CURRENT_DATE=$(date +%Y-%m-%d)
echo "Today is $CURRENT_DATE"

# Environment variables
echo "Home directory: $HOME"
echo "Current path: $PATH"
```

### Conditionals
```bash
#!/bin/bash

# If-else
FILE="/etc/nginx/nginx.conf"

if [ -f "$FILE" ]; then
    echo "Nginx config exists"
else
    echo "Nginx is not installed"
fi

# Check if a service is running
if systemctl is-active --quiet nginx; then
    echo "Nginx is running"
else
    echo "Nginx is stopped"
    sudo systemctl start nginx
fi

# Numeric comparison
DISK_USAGE=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -gt 80 ]; then
    echo "WARNING: Disk usage is above 80%!"
fi
```

### Loops
```bash
#!/bin/bash

# For loop
for server in web1 web2 web3 db1; do
    echo "Checking $server..."
    ping -c 1 "$server" > /dev/null 2>&1
    if [ $? -eq 0 ]; then
        echo "  $server is up"
    else
        echo "  $server is DOWN!"
    fi
done

# While loop
COUNT=1
while [ $COUNT -le 5 ]; do
    echo "Attempt $COUNT"
    COUNT=$((COUNT + 1))
done

# Read file line by line
while IFS= read -r line; do
    echo "Processing: $line"
done < servers.txt
```

### Functions
```bash
#!/bin/bash

# Define function
check_service() {
    local SERVICE_NAME=$1
    if systemctl is-active --quiet "$SERVICE_NAME"; then
        echo "[OK] $SERVICE_NAME is running"
    else
        echo "[FAIL] $SERVICE_NAME is not running"
        return 1
    fi
}

# Use function
check_service nginx
check_service mongodb
check_service docker
```

### Practical Script: Server Health Check
```bash
#!/bin/bash
# health-check.sh — A simple server health checker

echo "=== Server Health Check ==="
echo "Date: $(date)"
echo "Hostname: $(hostname)"
echo ""

# CPU Load
echo "--- CPU Load ---"
uptime
echo ""

# Memory Usage
echo "--- Memory Usage ---"
free -h
echo ""

# Disk Usage
echo "--- Disk Usage ---"
df -h /
echo ""

# Running Services
echo "--- Key Services ---"
for svc in nginx docker mongodb; do
    if command -v systemctl &> /dev/null; then
        if systemctl is-active --quiet "$svc" 2>/dev/null; then
            echo "[RUNNING] $svc"
        else
            echo "[STOPPED] $svc"
        fi
    fi
done
echo ""

# Network
echo "--- Network ---"
echo "IP Address: $(hostname -I 2>/dev/null || echo 'N/A')"
echo ""
echo "=== Check Complete ==="
```

---

## 2.11 Important Files to Know

| File | Purpose |
|------|---------|
| `/etc/hosts` | Local DNS mapping |
| `/etc/hostname` | System hostname |
| `/etc/passwd` | User account info |
| `/etc/shadow` | Encrypted passwords |
| `/etc/ssh/sshd_config` | SSH server configuration |
| `/etc/crontab` | Scheduled tasks |
| `~/.bashrc` | User's bash configuration |
| `~/.ssh/` | SSH keys and config |

---

## Hands-On Labs

### Lab 1: File System Explorer
1. Create a directory structure: `/home/you/devops-lab/{scripts,configs,logs}`
2. Create files in each directory
3. Set permissions: scripts (755), configs (644), logs (666)
4. Verify with `ls -la`

### Lab 2: Log Analyzer Script
Write a script that:
1. Takes a log file as input
2. Counts the number of ERROR, WARN, and INFO lines
3. Shows the top 10 most frequent error messages
4. Outputs a summary report

### Lab 3: User Management Script
Write a script that:
1. Creates a new user
2. Adds them to the `devops` group
3. Creates their SSH directory with correct permissions
4. Generates an SSH key pair for them

### Lab 4: System Setup Automation
Write a script that automates setting up a new Ubuntu server:
1. Updates the system
2. Installs essential packages (git, curl, wget, vim, htop)
3. Creates a non-root user
4. Configures basic firewall rules
5. Sets the timezone

---

## Quiz

1. What does `chmod 755` mean?
2. How do you find all `.log` files modified in the last 24 hours?
3. What's the difference between `>` and `>>`?
4. How do you check if a service is running?
5. Write a one-liner to find the 5 largest files in `/var/log`

---

**Previous: [01 — Introduction ←](../01-Introduction/README.md) | Next: [03 — Networking →](../03-Networking/README.md)**
