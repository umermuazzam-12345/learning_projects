# Module 03 — Networking Basics for DevOps

## Learning Objectives
- Understand the OSI and TCP/IP models
- Know how DNS works (and how to troubleshoot it)
- Understand HTTP/HTTPS, ports, and protocols
- Configure firewalls and security groups
- Grasp load balancing concepts

> **Why Networking?** Every time your React app calls your Express API, networking makes it happen. In DevOps, you manage this at scale.

---

## 3.1 The OSI Model (Simplified)

```
Layer 7 — Application    │ HTTP, HTTPS, DNS, FTP, SSH
Layer 6 — Presentation   │ SSL/TLS encryption, data formatting
Layer 5 — Session        │ Session management
Layer 4 — Transport      │ TCP (reliable), UDP (fast)
Layer 3 — Network        │ IP addresses, routing
Layer 2 — Data Link      │ MAC addresses, switches
Layer 1 — Physical       │ Cables, wireless signals
```

### What You Need to Remember:
- **Layer 7 (Application)**: Where your MERN app lives — HTTP requests, API calls
- **Layer 4 (Transport)**: TCP (your API calls) vs UDP (video streaming)
- **Layer 3 (Network)**: IP addresses — how machines find each other

---

## 3.2 IP Addresses

### IPv4
```
Format: 192.168.1.100 (four octets, 0-255 each)

Types:
- Public IP:  Unique on the internet (like your deployed app's URL)
- Private IP: Only accessible within a network (like localhost)

Private IP Ranges:
- 10.0.0.0     – 10.255.255.255     (Class A)
- 172.16.0.0   – 172.31.255.255     (Class B)
- 192.168.0.0  – 192.168.255.255    (Class C)

Special:
- 127.0.0.1    = localhost (your machine)
- 0.0.0.0      = all interfaces
```

### Subnetting (Simplified)
```
192.168.1.0/24 means:
- Network: 192.168.1.x
- Hosts: 192.168.1.1 to 192.168.1.254 (254 usable)
- /24 = 255.255.255.0 subnet mask

Common CIDR notations:
/32 = 1 IP         (single host)
/24 = 256 IPs      (small network)
/16 = 65,536 IPs   (medium network)
/8  = 16M IPs      (large network)
```

### MERN Analogy:
- IP address = your apartment building's street address
- Port number = the apartment number
- `localhost:3000` = your building, apartment 3000

---

## 3.3 DNS — Domain Name System

DNS translates domain names (google.com) to IP addresses (142.250.80.46).

### How DNS Resolution Works
```
You type "myapp.com" in browser
        │
        ▼
1. Browser cache (already visited?)
        │ No
        ▼
2. OS cache (/etc/hosts file)
        │ No
        ▼
3. Recursive DNS Resolver (ISP or 8.8.8.8)
        │ No
        ▼
4. Root DNS Server → "Ask .com server"
        │
        ▼
5. TLD Server (.com) → "Ask myapp.com's nameserver"
        │
        ▼
6. Authoritative Nameserver → "myapp.com = 203.0.113.50"
        │
        ▼
7. IP returned, browser connects
```

### DNS Record Types
| Type | Purpose | Example |
|------|---------|---------|
| **A** | Domain → IPv4 | `myapp.com → 203.0.113.50` |
| **AAAA** | Domain → IPv6 | `myapp.com → 2001:db8::1` |
| **CNAME** | Domain → Domain (alias) | `www.myapp.com → myapp.com` |
| **MX** | Mail server | `myapp.com → mail.myapp.com` |
| **TXT** | Text records (verification) | SPF, DKIM records |
| **NS** | Nameserver | `myapp.com → ns1.provider.com` |

### DNS Troubleshooting
```bash
# Look up a domain
nslookup myapp.com
dig myapp.com

# Detailed DNS query
dig myapp.com +trace        # Full resolution path

# Check specific record types
dig myapp.com MX            # Mail records
dig myapp.com CNAME         # Alias records

# Test with specific DNS server
dig @8.8.8.8 myapp.com     # Ask Google's DNS

# Check local DNS
cat /etc/hosts              # Local DNS overrides
cat /etc/resolv.conf        # DNS server config
```

---

## 3.4 HTTP/HTTPS

### HTTP Request/Response (You Know This!)
```
Client (React)                              Server (Express)
     │                                           │
     │──── GET /api/users HTTP/1.1 ────────────→│
     │     Host: api.myapp.com                   │
     │     Authorization: Bearer xyz123          │
     │                                           │
     │←─── HTTP/1.1 200 OK ─────────────────────│
     │     Content-Type: application/json        │
     │     {"users": [...]}                      │
```

### HTTP Methods Review
| Method | Purpose | Idempotent |
|--------|---------|------------|
| GET | Retrieve data | Yes |
| POST | Create resource | No |
| PUT | Update (full replace) | Yes |
| PATCH | Update (partial) | No |
| DELETE | Remove resource | Yes |

### HTTP Status Codes
```
1xx — Informational
2xx — Success        (200 OK, 201 Created, 204 No Content)
3xx — Redirection    (301 Moved, 302 Found, 304 Not Modified)
4xx — Client Error   (400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found)
5xx — Server Error   (500 Internal Error, 502 Bad Gateway, 503 Service Unavailable)
```

### HTTPS and TLS
```
HTTP  = Data sent in plain text (anyone can read it)
HTTPS = Data encrypted with TLS (secure)

TLS Handshake (simplified):
1. Client: "Hello, I support these encryption methods"
2. Server: "Let's use this method. Here's my certificate"
3. Client: Verifies certificate, generates session key
4. Both: Communicate using encrypted session key
```

---

## 3.5 Ports

```
Well-Known Ports (0-1023):
- 22    SSH (remote access)
- 80    HTTP
- 443   HTTPS
- 53    DNS
- 25    SMTP (email)
- 3306  MySQL (by convention)
- 5432  PostgreSQL (by convention)
- 27017 MongoDB (by convention)

Your MERN Stack Ports:
- 3000  React dev server
- 5000  Express API (or 8080)
- 27017 MongoDB
```

### Check Open Ports
```bash
# What's listening?
ss -tulnp                    # All listening ports
ss -tulnp | grep :3000       # Is something on port 3000?
lsof -i :3000                # What process uses port 3000?

# Scan a remote host
nmap -sT target.com          # TCP scan
nmap -p 80,443 target.com    # Scan specific ports
```

---

## 3.6 Firewalls

A firewall controls what network traffic is allowed in and out.

### UFW (Ubuntu's Uncomplicated Firewall)
```bash
# Enable/disable
sudo ufw enable
sudo ufw disable
sudo ufw status verbose

# Allow/deny
sudo ufw allow 22/tcp          # Allow SSH
sudo ufw allow 80/tcp          # Allow HTTP
sudo ufw allow 443/tcp         # Allow HTTPS
sudo ufw allow 3000/tcp        # Allow your app
sudo ufw deny 23/tcp           # Block telnet

# Allow from specific IP
sudo ufw allow from 192.168.1.100 to any port 22

# Delete rule
sudo ufw delete allow 3000/tcp

# Default policies
sudo ufw default deny incoming
sudo ufw default allow outgoing
```

### iptables (Advanced)
```bash
# View rules
sudo iptables -L -n -v

# Allow SSH
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT

# Allow HTTP/HTTPS
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT

# Drop all other incoming
sudo iptables -A INPUT -j DROP
```

### MERN Analogy:
Firewalls are like Express middleware that checks incoming requests:
```javascript
// This is essentially what a firewall does
app.use((req, res, next) => {
  if (allowedPorts.includes(req.port)) {
    next(); // Allow
  } else {
    res.status(403).send('Blocked'); // Deny
  }
});
```

---

## 3.7 Load Balancing

### What is Load Balancing?
Distributing traffic across multiple servers so no single server gets overwhelmed.

```
                    ┌──→ Server 1 (Express App)
Users ──→ Load    ──┼──→ Server 2 (Express App)
          Balancer  └──→ Server 3 (Express App)
```

### Load Balancing Algorithms
| Algorithm | How It Works |
|-----------|-------------|
| **Round Robin** | Rotates through servers (1→2→3→1→2→3) |
| **Least Connections** | Sends to server with fewest active connections |
| **IP Hash** | Same client always goes to same server |
| **Weighted** | Servers get traffic proportional to their capacity |

### Layer 4 vs Layer 7 Load Balancing
```
Layer 4 (Transport):
- Routes based on IP and port
- Faster, less intelligent
- Can't inspect HTTP content

Layer 7 (Application):
- Routes based on URL, headers, cookies
- Slower, more intelligent
- Can do path-based routing:
  /api/*  → API servers
  /*      → Frontend servers
```

### Nginx as Load Balancer (Preview)
```nginx
upstream backend {
    server 192.168.1.10:3000;
    server 192.168.1.11:3000;
    server 192.168.1.12:3000;
}

server {
    listen 80;
    location / {
        proxy_pass http://backend;
    }
}
```

---

## 3.8 SSH — Secure Shell

### Basic SSH
```bash
# Connect to a server
ssh user@server-ip
ssh -p 2222 user@server-ip     # Custom port

# SSH Key Authentication (more secure than passwords)
ssh-keygen -t ed25519 -C "your@email.com"
# Creates: ~/.ssh/id_ed25519 (private) and ~/.ssh/id_ed25519.pub (public)

# Copy public key to server
ssh-copy-id user@server-ip

# SSH Config (shortcut connections)
# ~/.ssh/config
Host myserver
    HostName 203.0.113.50
    User deploy
    Port 22
    IdentityFile ~/.ssh/id_ed25519

# Now just type:
ssh myserver
```

### SCP and SSH Tunneling
```bash
# Copy file to server
scp file.txt user@server:/path/

# Copy from server
scp user@server:/path/file.txt ./

# SSH Tunnel (access remote service locally)
ssh -L 8080:localhost:3000 user@server
# Now localhost:8080 → server's localhost:3000
```

---

## 3.9 Practical Network Troubleshooting

### Troubleshooting Checklist
```
"My app isn't accessible" debugging flow:

1. Is the server running?
   $ systemctl status myapp

2. Is it listening on the right port?
   $ ss -tulnp | grep :3000

3. Is the firewall blocking?
   $ sudo ufw status

4. Can you reach the server?
   $ ping server-ip

5. Can you reach the port?
   $ telnet server-ip 3000
   $ curl http://server-ip:3000

6. Is DNS resolving correctly?
   $ dig myapp.com

7. Are there network issues in between?
   $ traceroute server-ip
   $ mtr server-ip
```

---

## Hands-On Labs

### Lab 1: DNS Investigation
1. Use `dig` to find the IP addresses of 5 popular websites
2. Check their DNS records (A, CNAME, MX, NS)
3. Modify your `/etc/hosts` to create a custom local domain

### Lab 2: Firewall Configuration
1. Set up UFW on a Linux VM
2. Allow only SSH (22), HTTP (80), and HTTPS (443)
3. Block all other incoming traffic
4. Test with `nmap` from another machine

### Lab 3: SSH Key Setup
1. Generate an SSH key pair
2. Set up key-based authentication to a server (or GitHub)
3. Create an SSH config file with aliases
4. Set up an SSH tunnel

### Lab 4: Simple Load Balancer
1. Run 3 instances of a simple Node.js HTTP server on different ports
2. Configure Nginx as a load balancer in front of them
3. Use `curl` in a loop to verify round-robin distribution

---

## Quiz

1. What's the difference between TCP and UDP?
2. What DNS record type maps a domain to an IP address?
3. What port does HTTPS use by default?
4. Explain the difference between Layer 4 and Layer 7 load balancing
5. How would you troubleshoot "connection refused" on port 3000?

---

**Previous: [02 — Linux Fundamentals ←](../02-Linux-Fundamentals/README.md) | Next: [04 — Git Advanced →](../04-Git-Advanced/README.md)**
