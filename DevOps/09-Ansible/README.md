# Module 09 — Configuration Management with Ansible

## Learning Objectives
- Understand configuration management and why it's needed
- Write Ansible playbooks and roles
- Manage server inventory
- Automate application deployment with Ansible
- Understand Ansible vs Terraform (when to use which)

> **Terraform vs Ansible**: Terraform creates infrastructure (VMs, networks, databases). Ansible configures what's ON the infrastructure (install software, deploy apps, manage configs).

---

## 9.1 What is Configuration Management?

### The Problem
```
You have 20 servers. You need to:
- Install Node.js 20 on all of them
- Configure Nginx as reverse proxy
- Deploy your MERN app
- Set up log rotation
- Apply security patches

Manual approach: SSH into each server, run commands → tedious, error-prone
Ansible approach: Write it once, run against all 20 servers → consistent, repeatable
```

### Ansible Key Features
- **Agentless**: No software needed on target servers (uses SSH)
- **Declarative**: Describe desired state, Ansible figures out how
- **Idempotent**: Run it 10 times, same result as running once
- **YAML-based**: Easy to read and write

---

## 9.2 Ansible Architecture

```
┌─────────────────┐
│ Control Node     │  ← Your laptop or CI server
│ (Ansible)        │
│                  │
│ ┌─────────────┐  │       SSH
│ │ Inventory   │──────→ ┌──────────────┐
│ │ Playbooks   │──────→ │ Web Server 1 │
│ │ Roles       │──────→ │ Web Server 2 │
│ └─────────────┘──────→ │ DB Server 1  │
│                  │     └──────────────┘
└─────────────────┘      Managed Nodes
```

---

## 9.3 Getting Started

### Installation
```bash
# Ubuntu/Debian
sudo apt install ansible

# macOS
brew install ansible

# pip (any OS)
pip install ansible

# Verify
ansible --version
```

### Inventory File
```ini
# inventory.ini

[webservers]
web1 ansible_host=54.123.45.67 ansible_user=ubuntu
web2 ansible_host=54.123.45.68 ansible_user=ubuntu

[databases]
db1 ansible_host=10.0.1.50 ansible_user=ubuntu

[staging:children]
webservers
databases

[all:vars]
ansible_ssh_private_key_file=~/.ssh/my-key.pem
```

### Test Connection
```bash
# Ping all servers
ansible all -i inventory.ini -m ping

# Run a command on all webservers
ansible webservers -i inventory.ini -m shell -a "uptime"
```

---

## 9.4 Playbooks

### Your First Playbook
```yaml
# setup-server.yml
---
- name: Setup web server
  hosts: webservers
  become: yes            # Run as sudo

  tasks:
    - name: Update apt cache
      apt:
        update_cache: yes
        cache_valid_time: 3600

    - name: Install essential packages
      apt:
        name:
          - git
          - curl
          - wget
          - htop
          - nginx
        state: present

    - name: Start and enable Nginx
      systemd:
        name: nginx
        state: started
        enabled: yes

    - name: Create app directory
      file:
        path: /var/www/myapp
        state: directory
        owner: ubuntu
        group: ubuntu
        mode: '0755'
```

```bash
ansible-playbook -i inventory.ini setup-server.yml
```

### Deploy MERN App Playbook
```yaml
# deploy-app.yml
---
- name: Deploy MERN application
  hosts: webservers
  become: yes
  vars:
    app_name: mern-app
    app_dir: /var/www/{{ app_name }}
    node_version: "20"
    repo_url: "https://github.com/youruser/mern-app.git"
    branch: main

  tasks:
    # Install Node.js
    - name: Install Node.js repository
      shell: curl -fsSL https://deb.nodesource.com/setup_{{ node_version }}.x | bash -
      args:
        creates: /etc/apt/sources.list.d/nodesource.list

    - name: Install Node.js
      apt:
        name: nodejs
        state: present

    # Clone/Update Application
    - name: Clone application repository
      git:
        repo: "{{ repo_url }}"
        dest: "{{ app_dir }}"
        version: "{{ branch }}"
        force: yes
      notify: restart app

    # Install Dependencies
    - name: Install npm dependencies
      npm:
        path: "{{ app_dir }}"
        production: yes

    # Environment Configuration
    - name: Copy environment file
      template:
        src: templates/env.j2
        dest: "{{ app_dir }}/.env"
        mode: '0600'
      notify: restart app

    # Systemd Service
    - name: Create systemd service
      template:
        src: templates/app.service.j2
        dest: /etc/systemd/system/{{ app_name }}.service
      notify:
        - reload systemd
        - restart app

    - name: Start and enable application
      systemd:
        name: "{{ app_name }}"
        state: started
        enabled: yes

    # Nginx Configuration
    - name: Configure Nginx reverse proxy
      template:
        src: templates/nginx.conf.j2
        dest: /etc/nginx/sites-available/{{ app_name }}
      notify: reload nginx

    - name: Enable Nginx site
      file:
        src: /etc/nginx/sites-available/{{ app_name }}
        dest: /etc/nginx/sites-enabled/{{ app_name }}
        state: link
      notify: reload nginx

  handlers:
    - name: reload systemd
      systemd:
        daemon_reload: yes

    - name: restart app
      systemd:
        name: "{{ app_name }}"
        state: restarted

    - name: reload nginx
      systemd:
        name: nginx
        state: reloaded
```

### Template Files (Jinja2)
```nginx
# templates/nginx.conf.j2
server {
    listen 80;
    server_name {{ domain_name }};

    location / {
        proxy_pass http://localhost:{{ app_port }};
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

```ini
# templates/env.j2
NODE_ENV=production
PORT={{ app_port }}
MONGO_URI={{ mongo_uri }}
JWT_SECRET={{ jwt_secret }}
```

```ini
# templates/app.service.j2
[Unit]
Description={{ app_name }}
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory={{ app_dir }}
ExecStart=/usr/bin/node server.js
Restart=on-failure
RestartSec=10
Environment=NODE_ENV=production

[Install]
WantedBy=multi-user.target
```

---

## 9.5 Ansible Roles

Roles organize playbooks into reusable components.

### Role Structure
```bash
# Create a role
ansible-galaxy init roles/nodejs
```

```
roles/
├── nodejs/
│   ├── tasks/
│   │   └── main.yml       # Tasks to execute
│   ├── handlers/
│   │   └── main.yml       # Event handlers
│   ├── templates/
│   │   └── ...            # Jinja2 templates
│   ├── files/
│   │   └── ...            # Static files
│   ├── vars/
│   │   └── main.yml       # Role variables
│   ├── defaults/
│   │   └── main.yml       # Default variables (overridable)
│   └── meta/
│       └── main.yml       # Role metadata and dependencies
├── nginx/
│   └── ...
└── mongodb/
    └── ...
```

### Using Roles
```yaml
# site.yml
---
- name: Configure web servers
  hosts: webservers
  become: yes
  roles:
    - nodejs
    - nginx
    - role: deploy-app
      vars:
        app_port: 5000
        branch: main

- name: Configure database servers
  hosts: databases
  become: yes
  roles:
    - mongodb
```

### Ansible Galaxy (Community Roles)
```bash
# Search for roles
ansible-galaxy search nginx

# Install a role
ansible-galaxy install geerlingguy.docker
ansible-galaxy install geerlingguy.nodejs

# Use in playbook
- hosts: webservers
  roles:
    - geerlingguy.docker
    - geerlingguy.nodejs
```

---

## 9.6 Ansible Vault (Secrets Management)

```bash
# Create encrypted file
ansible-vault create secrets.yml

# Encrypt existing file
ansible-vault encrypt vars/secrets.yml

# Decrypt for editing
ansible-vault edit vars/secrets.yml

# Run playbook with vault
ansible-playbook site.yml --ask-vault-pass
ansible-playbook site.yml --vault-password-file ~/.vault_pass
```

```yaml
# vars/secrets.yml (encrypted)
mongo_uri: "mongodb://admin:secret@db1:27017/mydb"
jwt_secret: "super-secret-jwt-key"
api_keys:
  stripe: "sk_live_xxxxx"
  sendgrid: "SG.xxxxx"
```

---

## 9.7 Terraform + Ansible Together

```
Terraform                         Ansible
(Infrastructure)                  (Configuration)

Create VPC         ──→           Install Docker
Create EC2         ──→           Deploy application
Create RDS         ──→           Configure Nginx
Create Security    ──→           Set up monitoring
Groups

terraform apply    ──→           ansible-playbook site.yml
```

### Pipeline Example
```yaml
# CI/CD Pipeline
steps:
  - terraform init && terraform apply    # Create infrastructure
  - ansible-playbook deploy.yml          # Configure and deploy
```

---

## Hands-On Labs

### Lab 1: First Playbook
1. Set up a VM (local or cloud)
2. Create an inventory file
3. Write a playbook to install Nginx
4. Run the playbook and verify

### Lab 2: Deploy MERN App
1. Write a playbook that deploys a Node.js app
2. Include Nginx reverse proxy configuration
3. Use templates for environment-specific configs
4. Test the deployment

### Lab 3: Roles
1. Create roles for: nodejs, nginx, app-deploy
2. Compose them in a site.yml
3. Test on multiple servers

### Lab 4: Ansible + Terraform
1. Use Terraform to create 2 EC2 instances
2. Generate an Ansible inventory from Terraform outputs
3. Use Ansible to configure the instances
4. Deploy your app

---

## Quiz

1. What is the difference between Terraform and Ansible?
2. What does "idempotent" mean in the context of Ansible?
3. Why is Ansible called "agentless"?
4. What are Ansible roles and why use them?
5. How do you manage secrets in Ansible?

---

**Previous: [08 — Terraform ←](../08-Terraform/README.md) | Next: [10 — Cloud AWS →](../10-Cloud-AWS/README.md)**
