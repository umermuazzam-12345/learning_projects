# Module 15 — Site Reliability Engineering (SRE)

## Learning Objectives
- Understand SRE principles and how it relates to DevOps
- Define and measure SLIs, SLOs, and SLAs
- Implement error budgets
- Conduct blameless post-mortems
- Build reliable systems with proper incident management

> **SRE in one line:** "What happens when you ask a software engineer to design an operations function." — Ben Treynor, Google

---

## 15.1 SRE vs DevOps

```
DevOps:  A culture and set of practices
SRE:     A specific implementation of DevOps principles

DevOps says:     "Reduce silos between dev and ops"
SRE says:        "Here's exactly how: SLOs, error budgets, toil reduction"

DevOps says:     "Automate everything"
SRE says:        "Automate specifically to reduce toil below 50% of work"

DevOps says:     "Measure everything"
SRE says:        "Measure these specific things: SLIs, SLOs, error budgets"
```

---

## 15.2 SLIs, SLOs, and SLAs

### Definitions
```
SLI (Service Level Indicator):
  A measurement of service behavior
  "What we measure"
  Example: 95th percentile latency of API responses

SLO (Service Level Objective):
  A target for an SLI
  "What we aim for"
  Example: 95th percentile latency < 200ms

SLA (Service Level Agreement):
  A contract with consequences for missing objectives
  "What we promise (with penalties)"
  Example: 99.9% uptime or customer gets credits
```

### Common SLIs for a MERN App

| SLI | What It Measures | How to Measure |
|-----|-----------------|----------------|
| **Availability** | Is the service up? | Successful requests / Total requests |
| **Latency** | How fast is it? | p50, p95, p99 response times |
| **Error Rate** | How often does it fail? | 5xx responses / Total responses |
| **Throughput** | How much traffic? | Requests per second |

### SLO Examples
```
API Service SLOs:
├── Availability:  99.9% of requests succeed (over 30 days)
├── Latency:       95% of requests < 200ms
├── Latency:       99% of requests < 1000ms
└── Error Rate:    < 0.1% server errors

What does 99.9% availability mean?
├── Per day:    86.4 seconds of downtime allowed
├── Per month:  43.2 minutes of downtime allowed
└── Per year:   8.76 hours of downtime allowed
```

### The Nines Table
```
Availability  Downtime/Year   Downtime/Month   Downtime/Day
99%           3.65 days       7.3 hours        14.4 min
99.9%         8.76 hours      43.2 min         86.4 sec
99.95%        4.38 hours      21.6 min         43.2 sec
99.99%        52.6 min        4.32 min         8.64 sec
99.999%       5.26 min        25.9 sec         0.86 sec
```

---

## 15.3 Error Budgets

### What is an Error Budget?
```
If your SLO is 99.9% availability:
  Error budget = 100% - 99.9% = 0.1%
  That's 43.2 minutes of downtime per month

Think of it as a "budget" you can "spend":
  ├── Deploying risky features
  ├── Planned maintenance
  ├── Unexpected incidents
  └── Experiments

If budget is remaining:  Push features faster! Take more risks!
If budget is exhausted:  STOP shipping features. Focus on reliability.
```

### Error Budget Policy
```
Error Budget Status          Action
─────────────────────        ──────
> 50% remaining              Normal development pace
25-50% remaining             Increase testing, slow down risky changes
< 25% remaining              Feature freeze for non-reliability work
0% (exhausted)               All hands on reliability improvements
```

### Tracking Error Budget
```
Month started:  43.2 minutes of budget
Week 1:         2 minutes of downtime → 41.2 min remaining
Week 2:         5 minutes (bad deploy) → 36.2 min remaining
Week 3:         0 minutes → 36.2 min remaining
Week 4:         1 minute → 35.2 min remaining

End of month: 35.2 min remaining ✅ (81% of budget unused)
→ Team can continue shipping features aggressively
```

---

## 15.4 Incident Management

### Incident Severity Levels
```
SEV1 (Critical):  Service completely down, all users affected
                   Response: Immediate, all-hands
                   Example: Database is unreachable

SEV2 (Major):     Significant degradation, many users affected
                   Response: Within 30 minutes, on-call + team lead
                   Example: API latency 10x normal

SEV3 (Minor):     Partial degradation, some users affected
                   Response: Within 2 hours, on-call engineer
                   Example: One API endpoint returning errors

SEV4 (Low):       Minor issue, few users affected
                   Response: Next business day
                   Example: UI cosmetic bug in edge case
```

### Incident Response Process
```
1. DETECT       Monitoring alerts fire
                │
2. RESPOND      On-call acknowledges, assesses severity
                │
3. COMMUNICATE  Update status page, notify stakeholders
                │
4. MITIGATE     Stop the bleeding (rollback, scale up, failover)
                │
5. RESOLVE      Fix the root cause
                │
6. FOLLOW UP    Post-mortem within 48 hours
```

### On-Call Best Practices
- Rotate on-call weekly among team members
- Clear escalation paths
- Runbooks for common incidents
- Compensation for on-call duty
- Maximum alert frequency (avoid burnout)

---

## 15.5 Blameless Post-Mortems

### Template
```markdown
# Incident Post-Mortem: [Title]

**Date:** 2026-03-28
**Duration:** 45 minutes
**Severity:** SEV2
**Author:** [Name]

## Summary
Brief description of what happened and its impact.

## Timeline (all times UTC)
- 14:00 — Monitoring alert: API error rate > 5%
- 14:05 — On-call engineer acknowledges
- 14:10 — Identified: new deployment caused MongoDB connection pool exhaustion
- 14:15 — Rolled back to previous version
- 14:20 — Error rate returning to normal
- 14:45 — Confirmed fully resolved

## Impact
- 2,500 users experienced errors
- 15% of API requests failed for 45 minutes
- Error budget consumed: 5 minutes

## Root Cause
The new deployment increased the default MongoDB connection pool from 10 to 100
connections per pod. With 5 pods, this created 500 connections, exceeding
MongoDB's 200 connection limit.

## What Went Well
- Alert fired within 2 minutes of issue starting
- On-call responded within 5 minutes
- Rollback was smooth and quick

## What Went Wrong
- No load testing on the new connection pool settings
- MongoDB connection limit wasn't documented
- No alert on MongoDB connection count

## Action Items
| Action | Owner | Priority | Due Date |
|--------|-------|----------|----------|
| Add MongoDB connection count alert | Alice | P1 | 2026-04-01 |
| Document MongoDB connection limits | Bob | P2 | 2026-04-05 |
| Add connection pool config to load tests | Carol | P2 | 2026-04-10 |
| Review all services' connection pool settings | Team | P3 | 2026-04-15 |
```

### Blameless Culture
- **Focus on systems, not people**: "The deploy process allowed this" not "John broke production"
- **Assume good intentions**: Everyone was trying to do their best
- **Ask "how" not "who"**: "How did this happen?" not "Who did this?"
- **Improve the system**: Make it harder for the same mistake to happen again

---

## 15.6 Toil Reduction

### What is Toil?
```
Toil = Manual, repetitive, automatable work that scales linearly with service growth

Examples of toil:
- Manually restarting crashed services
- Manually scaling services during traffic spikes
- Manually rotating SSL certificates
- Manually provisioning new environments
- Manually checking logs for errors

SRE target: Keep toil below 50% of engineering time
```

### Toil Elimination Strategy
```
1. Identify:   Track time spent on repetitive tasks (for 2 weeks)
2. Measure:    Calculate toil percentage
3. Prioritize: Rank by frequency × time-per-occurrence
4. Automate:   Build tooling to eliminate top toil items
5. Repeat:     Continuously measure and reduce
```

---

## 15.7 Reliability Patterns

### Retries with Exponential Backoff
```javascript
async function fetchWithRetry(url, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await fetch(url);
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      const delay = Math.pow(2, i) * 1000; // 1s, 2s, 4s
      await new Promise(resolve => setTimeout(resolve, delay));
    }
  }
}
```

### Circuit Breaker
```
Closed (normal)    → requests flow through
                   → if failures > threshold, switch to Open

Open (failing)     → requests immediately fail (don't overload failing service)
                   → after timeout, switch to Half-Open

Half-Open (testing)→ allow some requests through
                   → if they succeed, switch to Closed
                   → if they fail, switch back to Open
```

### Graceful Degradation
```javascript
// If recommendation service is down, show popular items instead
async function getRecommendations(userId) {
  try {
    return await recommendationService.getForUser(userId);
  } catch (error) {
    logger.warn('Recommendation service unavailable, falling back');
    return await getPopularItems(); // Degraded but functional
  }
}
```

---

## Hands-On Labs

### Lab 1: Define SLOs
1. Pick your MERN app (or any web app)
2. Define 3 SLIs (availability, latency, error rate)
3. Set SLO targets for each
4. Calculate the error budget

### Lab 2: Implement SLO Monitoring
1. Add Prometheus metrics for your SLIs
2. Create Grafana dashboards showing SLO compliance
3. Set up alerts when SLO budget is being consumed too fast

### Lab 3: Incident Simulation
1. Inject a failure into your app (increase latency, return errors)
2. Practice the incident response process
3. Write a blameless post-mortem

### Lab 4: Toil Audit
1. Track your manual operational tasks for a week
2. Categorize them as toil vs non-toil
3. Pick the top toil item and automate it

---

## Quiz

1. What is the difference between an SLI, SLO, and SLA?
2. How does an error budget work?
3. What makes a post-mortem "blameless"?
4. What is "toil" in SRE and why should it be below 50%?
5. How much monthly downtime does a 99.9% SLO allow?

---

**Previous: [14 — Service Mesh ←](../14-Service-Mesh/README.md) | Next: [16 — Capstone Projects →](../16-Capstone-Projects/README.md)**
