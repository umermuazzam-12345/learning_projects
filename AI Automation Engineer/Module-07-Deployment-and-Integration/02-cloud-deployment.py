"""
Module 07 - Lesson 02: Cloud Deployment for AI Applications
============================================================

You've deployed MERN apps to Vercel/Heroku/Railway. Deploying AI apps
is similar but with extra considerations:
- API key security (OpenAI keys are expensive if leaked)
- Cold start times (AI models are heavier than Express servers)
- Timeout limits (AI responses can take 30-60s, serverless often caps at 10s)
- Cost management (every API call costs money)

We'll cover: Railway, Render, AWS Lambda, webhooks, and monitoring.
"""

import os
import json
import time
import hashlib
import hmac
import logging
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field

# Configure logging -- essential for cloud debugging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


# =============================================================================
# SECTION 1: RAILWAY DEPLOYMENT
# =============================================================================
# Railway is like Vercel but better for Python/AI apps.
# You've probably used it for Node -- same flow for Python.

RAILWAY_CONFIG = """
# railway.toml -- like vercel.json but for Railway
[build]
builder = "nixpacks"         # Auto-detects Python from requirements.txt

[deploy]
startCommand = "uvicorn main:app --host 0.0.0.0 --port $PORT"
healthcheckPath = "/health"
healthcheckTimeout = 300      # 5 min -- AI apps need longer startup
restartPolicyType = "on_failure"
restartPolicyMaxRetries = 3

# Environment variables set in Railway dashboard:
# OPENAI_API_KEY=sk-...
# PYTHON_VERSION=3.11
"""

RAILWAY_PROCFILE = """
# Procfile -- Railway also supports this (like Heroku)
web: uvicorn main:app --host 0.0.0.0 --port $PORT --workers 2
"""

# Nixpacks config for Railway (auto-build system)
NIXPACKS_CONFIG = """
# nixpacks.toml -- fine-tune Railway's build
[phases.setup]
nixPkgs = ["python311", "gcc"]    # System packages needed

[phases.install]
cmds = ["pip install -r requirements.txt"]

[start]
cmd = "uvicorn main:app --host 0.0.0.0 --port $PORT"
"""


def create_railway_deployment_files(project_dir: str = "."):
    """
    Generate all files needed for Railway deployment.
    Like running 'vercel init' but manually for a Python AI app.
    """
    files = {
        "railway.toml": RAILWAY_CONFIG.strip(),
        "Procfile": "web: uvicorn main:app --host 0.0.0.0 --port $PORT --workers 2",
        ".python-version": "3.11",
        "runtime.txt": "python-3.11",
    }

    for filename, content in files.items():
        filepath = os.path.join(project_dir, filename)
        print(f"  Would create: {filepath}")
        print(f"  Content: {content[:80]}...")

    print("\nDeployment steps:")
    print("  1. railway login")
    print("  2. railway init")
    print("  3. railway up")
    print("  4. Set OPENAI_API_KEY in Railway dashboard -> Variables")

    return files


# =============================================================================
# SECTION 2: RENDER DEPLOYMENT
# =============================================================================
# Render is another great option -- free tier available.

RENDER_YAML = """
# render.yaml -- Infrastructure as Code for Render
# Like vercel.json but declares your entire infra
services:
  - type: web
    name: ai-api
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: OPENAI_API_KEY
        sync: false           # Must be set manually (security)
      - key: PYTHON_VERSION
        value: 3.11.0
    healthCheckPath: /health
    autoDeploy: true          # Deploy on git push (like Vercel)
    plan: starter              # $7/mo -- free tier has cold starts

  # Background worker for async AI tasks
  - type: worker
    name: ai-worker
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: python worker.py
    envVars:
      - key: OPENAI_API_KEY
        sync: false

databases:
  - name: ai-app-db
    plan: free
"""


# =============================================================================
# SECTION 3: AWS LAMBDA -- SERVERLESS AI FUNCTIONS
# =============================================================================
# This is like Vercel Serverless Functions but on AWS.
# Great for: infrequent AI tasks, webhook handlers, scheduled jobs.
# Bad for: streaming responses, long-running tasks (15 min limit).

def lambda_handler(event: dict, context) -> dict:
    """
    AWS Lambda handler for AI tasks.

    In Express terms, this is like a single route handler that
    gets invoked per request. The 'event' is like (req) and
    the return value is like res.json().

    Deploy with: Serverless Framework, SAM, or AWS CDK.
    """
    try:
        body = json.loads(event.get("body", "{}"))
        action = body.get("action", "summarize")
        text = body.get("text", "")

        if not text:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing 'text' field"}),
            }

        # In a real Lambda, you'd call OpenAI here
        # import openai
        # client = openai.OpenAI()
        # response = client.chat.completions.create(...)

        # Mock response for demo
        result = {
            "action": action,
            "input_length": len(text),
            "result": f"[AI would {action} this text]",
            "timestamp": datetime.now().isoformat(),
        }

        logger.info(f"Lambda processed {action} request, {len(text)} chars")

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",  # CORS for your React frontend
            },
            "body": json.dumps(result),
        }

    except Exception as e:
        logger.error(f"Lambda error: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Internal server error"}),
        }


# Serverless Framework config (serverless.yml)
SERVERLESS_YML = """
# serverless.yml -- like a specialized deployment config
# Install: npm install -g serverless  (you know npm!)
service: ai-functions

provider:
  name: aws
  runtime: python3.11
  region: us-east-1
  timeout: 60                 # AI needs more than default 6s
  memorySize: 512             # More memory = faster execution
  environment:
    OPENAI_API_KEY: ${ssm:/ai-app/openai-key}  # From AWS Parameter Store

  # API Gateway settings (like Express routing)
  httpApi:
    cors:
      allowedOrigins:
        - https://your-react-app.vercel.app
      allowedMethods:
        - POST
        - OPTIONS

functions:
  summarize:
    handler: handler.summarize
    events:
      - httpApi:
          path: /summarize
          method: post
    timeout: 30

  analyze-sentiment:
    handler: handler.analyze_sentiment
    events:
      - httpApi:
          path: /sentiment
          method: post
    timeout: 15

  chat:
    handler: handler.chat
    events:
      - httpApi:
          path: /chat
          method: post
    timeout: 60               # Chat can take longer

  # Scheduled task -- like a cron job
  daily-report:
    handler: handler.daily_report
    events:
      - schedule: rate(1 day)  # Runs every 24 hours

plugins:
  - serverless-python-requirements  # Handles pip install for Lambda

custom:
  pythonRequirements:
    dockerizePip: true         # Build deps in Docker for Lambda compatibility
    slim: true                 # Strip unnecessary files
    strip: false               # Keep debug info
"""


# =============================================================================
# SECTION 4: WEBHOOK INTEGRATIONS
# =============================================================================
# Webhooks are the same concept as in Express:
# Someone POSTs to your endpoint when an event happens.

@dataclass
class WebhookConfig:
    """Configuration for a webhook endpoint."""
    secret: str
    url: str
    events: list = field(default_factory=lambda: ["message.created"])
    retry_count: int = 3
    timeout_seconds: int = 30


def verify_webhook_signature(
    payload: bytes,
    signature: str,
    secret: str
) -> bool:
    """
    Verify webhook signature -- CRITICAL for security.

    Same pattern as verifying Stripe webhooks in Express:
    const sig = req.headers['stripe-signature'];
    stripe.webhooks.constructEvent(req.body, sig, endpointSecret);

    In Python it's the same HMAC-SHA256 concept.
    """
    expected = hmac.new(
        secret.encode("utf-8"),
        payload,
        hashlib.sha256,
    ).hexdigest()

    # Constant-time comparison to prevent timing attacks
    return hmac.compare_digest(expected, signature)


def create_webhook_handler():
    """
    FastAPI webhook handler pattern.

    Think of this as your Express webhook route:
    app.post('/webhook', express.raw({type: '*/*'}), (req, res) => {...})
    """

    handler_code = '''
from fastapi import FastAPI, Request, HTTPException, Header
import json

app = FastAPI()

@app.post("/webhook/slack")
async def slack_webhook(request: Request):
    """Handle incoming Slack events (like Slack bot mentions)."""
    body = await request.json()

    # Slack sends a challenge for URL verification
    if body.get("type") == "url_verification":
        return {"challenge": body["challenge"]}

    # Handle actual events
    event = body.get("event", {})
    if event.get("type") == "app_mention":
        user_message = event.get("text", "")
        channel = event.get("channel")

        # Process with AI (would call OpenAI here)
        ai_response = f"AI processed: {user_message}"

        # Reply to Slack (would use slack_sdk)
        print(f"Would reply to {channel}: {ai_response}")

    return {"ok": True}


@app.post("/webhook/github")
async def github_webhook(
    request: Request,
    x_hub_signature_256: str = Header(None),
):
    """
    Handle GitHub webhooks -- trigger AI code review on PR.
    Same concept as your GitHub Actions but real-time.
    """
    body = await request.body()

    # Verify signature
    secret = os.environ.get("GITHUB_WEBHOOK_SECRET", "")
    if not verify_webhook_signature(body, x_hub_signature_256, secret):
        raise HTTPException(status_code=401, detail="Invalid signature")

    payload = json.loads(body)
    action = payload.get("action")

    if action == "opened" and "pull_request" in payload:
        pr = payload["pull_request"]
        diff_url = pr["diff_url"]
        # Fetch diff, send to AI for review, post comment back
        print(f"Would AI-review PR #{pr['number']}: {pr['title']}")

    return {"ok": True}
'''
    return handler_code


# =============================================================================
# SECTION 5: MONITORING AI APPLICATIONS
# =============================================================================

class AIAppMonitor:
    """
    Monitoring system for deployed AI applications.

    In Express, you might use: morgan, winston, Sentry, DataDog.
    Same tools work for Python: structlog, Sentry, DataDog, Prometheus.
    This class shows the patterns.
    """

    def __init__(self):
        self.request_log = []
        self.error_log = []
        self.cost_tracker = {
            "total_tokens": 0,
            "total_cost_usd": 0.0,
            "requests": 0,
        }
        self.start_time = time.time()

    def log_request(
        self,
        endpoint: str,
        input_tokens: int,
        output_tokens: int,
        model: str = "gpt-4o-mini",
        latency_ms: float = 0,
        status: str = "success",
    ):
        """Log an AI API request with cost tracking."""

        # Pricing per 1M tokens (as of late 2024)
        pricing = {
            "gpt-4o": {"input": 2.50, "output": 10.00},
            "gpt-4o-mini": {"input": 0.15, "output": 0.60},
            "gpt-4-turbo": {"input": 10.00, "output": 30.00},
        }

        model_pricing = pricing.get(model, pricing["gpt-4o-mini"])
        cost = (
            (input_tokens / 1_000_000) * model_pricing["input"]
            + (output_tokens / 1_000_000) * model_pricing["output"]
        )

        entry = {
            "timestamp": datetime.now().isoformat(),
            "endpoint": endpoint,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost_usd": round(cost, 6),
            "latency_ms": latency_ms,
            "status": status,
        }

        self.request_log.append(entry)
        self.cost_tracker["total_tokens"] += input_tokens + output_tokens
        self.cost_tracker["total_cost_usd"] += cost
        self.cost_tracker["requests"] += 1

        logger.info(
            f"[{endpoint}] {model} | {input_tokens}+{output_tokens} tokens | "
            f"${cost:.6f} | {latency_ms:.0f}ms | {status}"
        )

        return entry

    def log_error(self, endpoint: str, error: str, severity: str = "error"):
        """Log an error -- like Sentry.captureException()"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "endpoint": endpoint,
            "error": error,
            "severity": severity,
        }
        self.error_log.append(entry)
        logger.error(f"[{endpoint}] {severity}: {error}")
        return entry

    def get_dashboard_data(self) -> dict:
        """
        Return monitoring dashboard data.
        This would feed into Grafana/DataDog/your custom dashboard.
        Like the analytics endpoint in your Express apps.
        """
        uptime = time.time() - self.start_time

        # Calculate stats
        if self.request_log:
            latencies = [r["latency_ms"] for r in self.request_log if r["latency_ms"] > 0]
            avg_latency = sum(latencies) / len(latencies) if latencies else 0
            p95_latency = sorted(latencies)[int(len(latencies) * 0.95)] if len(latencies) > 1 else 0
        else:
            avg_latency = 0
            p95_latency = 0

        error_rate = (
            len(self.error_log) / max(len(self.request_log), 1) * 100
        )

        # Cost projections
        hours_running = uptime / 3600
        cost_per_hour = (
            self.cost_tracker["total_cost_usd"] / max(hours_running, 0.01)
        )

        return {
            "uptime_seconds": round(uptime, 2),
            "total_requests": self.cost_tracker["requests"],
            "total_errors": len(self.error_log),
            "error_rate_pct": round(error_rate, 2),
            "avg_latency_ms": round(avg_latency, 2),
            "p95_latency_ms": round(p95_latency, 2),
            "cost": {
                "total_usd": round(self.cost_tracker["total_cost_usd"], 4),
                "per_hour_usd": round(cost_per_hour, 4),
                "projected_daily_usd": round(cost_per_hour * 24, 2),
                "projected_monthly_usd": round(cost_per_hour * 24 * 30, 2),
                "total_tokens": self.cost_tracker["total_tokens"],
            },
            "recent_errors": self.error_log[-5:],
        }

    def check_cost_alert(self, daily_budget_usd: float = 10.0) -> Optional[dict]:
        """
        Check if costs are exceeding budget.
        Returns alert if projected daily cost > budget.
        """
        dashboard = self.get_dashboard_data()
        projected = dashboard["cost"]["projected_daily_usd"]

        if projected > daily_budget_usd:
            alert = {
                "type": "COST_ALERT",
                "severity": "warning" if projected < daily_budget_usd * 2 else "critical",
                "message": f"Projected daily cost ${projected:.2f} exceeds budget ${daily_budget_usd:.2f}",
                "projected_daily": projected,
                "budget": daily_budget_usd,
                "recommendation": "Consider: switch to gpt-4o-mini, reduce max_tokens, add caching",
            }
            logger.warning(f"COST ALERT: {alert['message']}")
            return alert
        return None


# =============================================================================
# SECTION 6: HEALTH CHECK & STATUS ENDPOINT
# =============================================================================

FASTAPI_MONITORING_ENDPOINTS = '''
# Add these to your FastAPI app for production monitoring

from fastapi import FastAPI
import time
import psutil  # pip install psutil

app = FastAPI()
monitor = AIAppMonitor()
start_time = time.time()

@app.get("/health")
async def health():
    """Basic health check -- load balancers/Railway hit this."""
    return {"status": "healthy", "uptime": time.time() - start_time}

@app.get("/metrics")
async def metrics():
    """
    Prometheus-style metrics endpoint.
    Like your Express /metrics route but with AI-specific data.
    """
    return monitor.get_dashboard_data()

@app.get("/status")
async def status():
    """Detailed status with system info."""
    return {
        "app": "ai-api",
        "version": "1.0.0",
        "uptime": time.time() - start_time,
        "system": {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage("/").percent,
        },
        "ai": monitor.get_dashboard_data(),
    }
'''


# =============================================================================
# SECTION 7: DEPLOYMENT CHECKLIST
# =============================================================================

DEPLOYMENT_CHECKLIST = """
AI App Deployment Checklist (for MERN developers)
==================================================

Pre-Deployment:
  [ ] API keys in environment variables (NOT in code)
  [ ] .env in .gitignore
  [ ] requirements.txt is up to date (pip freeze > requirements.txt)
  [ ] Health check endpoint exists (/health)
  [ ] CORS configured for your React frontend domain
  [ ] Rate limiting implemented
  [ ] Error handling returns proper HTTP codes (not raw OpenAI errors)
  [ ] Timeouts set (AI calls can hang)

Security:
  [ ] API key authentication on your endpoints
  [ ] Webhook signature verification
  [ ] Input validation (max length, allowed characters)
  [ ] Output sanitization (no prompt injection leaks)
  [ ] HTTPS enforced

Performance:
  [ ] Response caching for repeated queries (Redis)
  [ ] Streaming for long AI responses
  [ ] Async/await for non-blocking IO
  [ ] Connection pooling for database/vector DB
  [ ] Worker count tuned for your plan's memory

Monitoring:
  [ ] Structured logging (JSON format for cloud log aggregators)
  [ ] Error tracking (Sentry or similar)
  [ ] Cost tracking per endpoint
  [ ] Latency monitoring
  [ ] Alert on cost spikes

Cost Control:
  [ ] Daily budget alerts
  [ ] Token usage tracking
  [ ] Model selection per endpoint (don't use GPT-4 for everything)
  [ ] Caching frequent queries
  [ ] Rate limiting per user
"""


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Cloud Deployment for AI Applications")
    print("=" * 60)

    # --- Demo 1: Railway setup ---
    print("\n--- Railway Deployment Files ---")
    create_railway_deployment_files()

    # --- Demo 2: Webhook verification ---
    print("\n--- Webhook Signature Verification ---")
    secret = "my-webhook-secret"
    payload = b'{"event": "message.created", "data": "hello"}'
    sig = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    is_valid = verify_webhook_signature(payload, sig, secret)
    print(f"  Signature valid: {is_valid}")

    bad_sig = "definitely-not-valid"
    is_valid_bad = verify_webhook_signature(payload, bad_sig, secret)
    print(f"  Bad signature valid: {is_valid_bad}")

    # --- Demo 3: Lambda handler ---
    print("\n--- AWS Lambda Handler Demo ---")
    event = {
        "body": json.dumps({
            "action": "summarize",
            "text": "This is a long document that needs summarizing..."
        })
    }
    result = lambda_handler(event, None)
    print(f"  Status: {result['statusCode']}")
    print(f"  Body: {result['body']}")

    # --- Demo 4: Monitoring ---
    print("\n--- AI App Monitoring Demo ---")
    monitor = AIAppMonitor()

    # Simulate some requests
    import random
    endpoints = ["/summarize", "/chat", "/sentiment", "/embeddings"]
    models = ["gpt-4o-mini", "gpt-4o", "gpt-4o-mini"]

    for i in range(20):
        endpoint = random.choice(endpoints)
        model = random.choice(models)
        monitor.log_request(
            endpoint=endpoint,
            input_tokens=random.randint(100, 2000),
            output_tokens=random.randint(50, 1000),
            model=model,
            latency_ms=random.uniform(200, 3000),
            status="success" if random.random() > 0.1 else "error",
        )

    # Add some errors
    monitor.log_error("/chat", "OpenAI rate limit exceeded", "warning")
    monitor.log_error("/summarize", "Input too long (50k tokens)", "error")

    # Dashboard
    print("\n--- Monitoring Dashboard ---")
    dashboard = monitor.get_dashboard_data()
    print(json.dumps(dashboard, indent=2))

    # Cost alert
    print("\n--- Cost Alert Check ---")
    alert = monitor.check_cost_alert(daily_budget_usd=0.01)  # Low budget to trigger alert
    if alert:
        print(json.dumps(alert, indent=2))

    # Deployment checklist
    print(DEPLOYMENT_CHECKLIST)

    print("\n" + "=" * 60)
    print("Key Takeaways:")
    print("=" * 60)
    print("""
    1. Railway/Render: Easiest path -- git push to deploy (like Vercel)
    2. AWS Lambda: Best for sporadic tasks, bad for streaming
    3. ALWAYS verify webhook signatures (same as Stripe in Express)
    4. Monitor COSTS not just errors -- AI bills add up fast
    5. Health checks need longer timeouts for AI apps
    6. Use the deployment checklist before every production push
    """)
