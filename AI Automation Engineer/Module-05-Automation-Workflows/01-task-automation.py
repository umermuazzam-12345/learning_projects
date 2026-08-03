"""
Module 05 - Lesson 01: Task Automation
========================================
Automate the boring stuff: file operations, scheduling, emails,
file watching, and running system commands from Python.

Think of this as replacing shell scripts and cron jobs with Python.
Like Node's fs module + node-cron + nodemailer, but Python-native.

Prerequisites: pip install schedule watchdog
"""

import os
import shutil
import subprocess
import json
import time
from pathlib import Path
from datetime import datetime

# =============================================================================
# 1. FILE OPERATIONS WITH os/shutil/pathlib
# =============================================================================

def file_operations_demo():
    """
    os + shutil + pathlib = Node's fs module.
    pathlib is the modern way (like path.join but better).
    """
    # Path is like path.join() but object-oriented
    base = Path("./automation_demo")
    base.mkdir(exist_ok=True)

    # --- Create directory structure ---
    # Node: fs.mkdirSync('path', { recursive: true })
    for folder in ["input", "output", "archive", "logs"]:
        (base / folder).mkdir(exist_ok=True)
    print(f"Created directory structure in {base.absolute()}")

    # --- Write files ---
    # Node: fs.writeFileSync('file.txt', content)
    for i in range(5):
        filepath = base / "input" / f"report_{i+1}.txt"
        filepath.write_text(f"Report #{i+1}\nGenerated: {datetime.now()}\nData: sample content")
    print("Created 5 report files")

    # --- List files ---
    # Node: fs.readdirSync('path')
    files = list((base / "input").iterdir())
    print(f"Files in input: {[f.name for f in files]}")

    # Glob patterns - like glob in Node
    txt_files = list((base / "input").glob("*.txt"))
    print(f"Text files: {[f.name for f in txt_files]}")

    # Recursive glob
    all_files = list(base.rglob("*.*"))
    print(f"All files recursively: {len(all_files)}")

    # --- Copy and Move ---
    # Node: fs.copyFileSync(src, dest)
    src = base / "input" / "report_1.txt"
    dst = base / "output" / "report_1_copy.txt"
    shutil.copy2(src, dst)  # copy2 preserves metadata
    print(f"Copied {src.name} to output/")

    # Move file - like fs.renameSync()
    shutil.move(str(base / "input" / "report_5.txt"), str(base / "archive" / "report_5.txt"))
    print("Moved report_5.txt to archive/")

    # --- File info ---
    stat = src.stat()
    print(f"\nFile info for {src.name}:")
    print(f"  Size: {stat.st_size} bytes")
    print(f"  Modified: {datetime.fromtimestamp(stat.st_mtime)}")
    print(f"  Extension: {src.suffix}")
    print(f"  Stem: {src.stem}")

    return base


def organize_files_by_type(source_dir: str):
    """
    Practical example: Organize a messy downloads folder.
    Sorts files into subfolders by extension.
    """
    source = Path(source_dir)
    if not source.exists():
        print(f"Directory not found: {source_dir}")
        return

    extension_map = {
        "images": {".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp"},
        "documents": {".pdf", ".doc", ".docx", ".txt", ".xlsx", ".csv"},
        "code": {".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".css"},
        "data": {".json", ".xml", ".yaml", ".yml", ".sql"},
        "archives": {".zip", ".tar", ".gz", ".rar"},
    }

    moved_count = 0
    for file in source.iterdir():
        if file.is_dir():
            continue

        target_folder = "other"
        for folder, extensions in extension_map.items():
            if file.suffix.lower() in extensions:
                target_folder = folder
                break

        dest_dir = source / target_folder
        dest_dir.mkdir(exist_ok=True)
        shutil.move(str(file), str(dest_dir / file.name))
        moved_count += 1

    print(f"Organized {moved_count} files into subfolders")


# =============================================================================
# 2. SCHEDULING TASKS - Like node-cron but simpler
# =============================================================================

def scheduling_demo():
    """
    schedule library = simple cron-like task scheduling.
    For production, use APScheduler or Celery. This is great for scripts.

    pip install schedule
    """
    import schedule

    def daily_backup():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        print(f"[{timestamp}] Running daily backup...")

    def check_api_health():
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Health check: OK")

    def weekly_report():
        print(f"Generating weekly report for {datetime.now().strftime('%Y-%m-%d')}")

    # Schedule tasks - readable syntax
    schedule.every(10).seconds.do(check_api_health)     # For demo
    schedule.every().day.at("09:00").do(daily_backup)
    schedule.every().monday.at("08:00").do(weekly_report)
    schedule.every(30).minutes.do(lambda: print("30-min check"))

    print("Scheduled tasks:")
    for job in schedule.get_jobs():
        print(f"  {job}")

    # Run the scheduler loop (in production, this runs forever)
    print("\nRunning scheduler for 25 seconds (demo)...")
    end_time = time.time() + 25
    while time.time() < end_time:
        schedule.run_pending()
        time.sleep(1)

    schedule.clear()
    print("Scheduler stopped.")


# =============================================================================
# 3. EMAIL AUTOMATION - Like nodemailer
# =============================================================================

def send_email_demo():
    """
    smtplib = Python's built-in email sending. Like nodemailer for Node.
    This example shows the structure - fill in your SMTP credentials.
    """
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    from email.mime.base import MIMEBase
    from email import encoders

    def send_email(to: str, subject: str, body: str, attachment_path: str = None):
        """Send an email with optional attachment."""
        # Configure these - or use env variables (see Module 05 Lesson 03)
        SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
        SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
        SMTP_USER = os.getenv("SMTP_USER", "your-email@gmail.com")
        SMTP_PASS = os.getenv("SMTP_PASS", "your-app-password")

        msg = MIMEMultipart()
        msg["From"] = SMTP_USER
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "html"))

        # Attach file if provided
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(attachment_path)}")
                msg.attach(part)

        # Send (uncomment when you have real credentials)
        # with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        #     server.starttls()
        #     server.login(SMTP_USER, SMTP_PASS)
        #     server.send_message(msg)

        print(f"Email prepared: To={to}, Subject='{subject}'")
        return True

    # Example usage
    send_email(
        to="team@company.com",
        subject="Daily AI Pipeline Report",
        body="""
        <h2>Pipeline Report</h2>
        <p>Processed <strong>150</strong> documents today.</p>
        <ul>
            <li>Success: 145</li>
            <li>Failures: 5</li>
        </ul>
        """,
    )


# =============================================================================
# 4. FILE MONITORING WITH WATCHDOG - Like chokidar/nodemon
# =============================================================================

def file_watcher_demo():
    """
    watchdog watches filesystem changes. Like chokidar in Node.
    Great for: auto-processing uploads, triggering pipelines, hot-reload.

    pip install watchdog
    """
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler

    class FileHandler(FileSystemEventHandler):
        """React to file system events."""

        def on_created(self, event):
            if event.is_directory:
                return
            print(f"  NEW FILE: {event.src_path}")
            # Trigger processing pipeline here
            if event.src_path.endswith(".csv"):
                print(f"    -> Auto-processing CSV: {event.src_path}")

        def on_modified(self, event):
            if event.is_directory:
                return
            print(f"  MODIFIED: {event.src_path}")

        def on_deleted(self, event):
            if event.is_directory:
                return
            print(f"  DELETED: {event.src_path}")

    # Setup watcher
    watch_dir = "./automation_demo/input"
    Path(watch_dir).mkdir(parents=True, exist_ok=True)

    observer = Observer()
    observer.schedule(FileHandler(), watch_dir, recursive=False)
    observer.start()
    print(f"Watching {watch_dir} for changes...")

    # Simulate file creation to trigger the watcher
    try:
        time.sleep(1)
        test_file = Path(watch_dir) / "auto_detected.csv"
        test_file.write_text("name,value\ntest,123")
        time.sleep(2)

        test_file.write_text("name,value\ntest,456")  # Modify
        time.sleep(2)

        test_file.unlink()  # Delete
        time.sleep(1)
    finally:
        observer.stop()
        observer.join()
        print("Watcher stopped.")


# =============================================================================
# 5. SUBPROCESS - Running system commands from Python
# =============================================================================

def subprocess_demo():
    """
    subprocess = child_process.exec() / spawn() from Node.
    Run any CLI command and capture output.
    """
    # Simple command - like exec('ls')
    result = subprocess.run(
        ["python", "--version"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(f"Python version: {result.stdout.strip()}")
    print(f"Return code: {result.returncode}")  # 0 = success

    # Run git commands
    try:
        result = subprocess.run(
            ["git", "status", "--short"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            print(f"Git status:\n{result.stdout}")
        else:
            print(f"Git error: {result.stderr}")
    except FileNotFoundError:
        print("Git not found on PATH")

    # Run npm/node commands (you'll use this to bridge Python + Node)
    try:
        result = subprocess.run(
            ["node", "-e", "console.log(JSON.stringify({from: 'node', version: process.version}))"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            print(f"Node says: {data}")
    except FileNotFoundError:
        print("Node not found on PATH")

    # Chain commands with shell=True (be careful with user input!)
    result = subprocess.run(
        "echo 'Hello from shell' && python --version",
        shell=True,
        capture_output=True,
        text=True,
    )
    print(f"Shell output: {result.stdout.strip()}")


def run_with_retry(cmd: list[str], max_retries: int = 3, delay: float = 2.0):
    """Run a command with retry logic. Useful for flaky network operations."""
    for attempt in range(1, max_retries + 1):
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print(f"Command succeeded on attempt {attempt}")
            return result.stdout
        print(f"Attempt {attempt} failed: {result.stderr.strip()}")
        if attempt < max_retries:
            time.sleep(delay)

    raise RuntimeError(f"Command failed after {max_retries} attempts: {' '.join(cmd)}")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("TASK AUTOMATION")
    print("=" * 60)

    print("\n--- File Operations ---")
    base = file_operations_demo()

    print("\n--- Email Automation ---")
    send_email_demo()

    print("\n--- Subprocess ---")
    subprocess_demo()

    print("\n--- File Watcher (10 seconds) ---")
    file_watcher_demo()

    print("\n--- Scheduling (25 seconds) ---")
    scheduling_demo()

    # Cleanup demo files
    if base.exists():
        shutil.rmtree(base)
        print(f"\nCleaned up {base}")

    # =========================================================================
    # PRACTICE EXERCISES
    # =========================================================================
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)
    print("""
    1. Build a file organizer for your Downloads folder. Sort by type,
       move files older than 30 days to an archive folder.

    2. Create a scheduled task that scrapes a website every hour,
       compares with previous data, and sends an email on changes.

    3. Build a file watcher that auto-processes CSVs: when a new CSV
       appears in a folder, clean it with pandas and save to output/.

    4. Write a deployment script using subprocess: pull git, install
       deps, run tests, build, and deploy. Add retry logic for each step.

    5. Combine all techniques: watch a folder for JSON config files,
       process them with AI, save results to DB, email a report.
    """)
