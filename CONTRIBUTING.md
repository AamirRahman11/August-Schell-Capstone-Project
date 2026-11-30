# Adding a scenario

Create `scenarios/<name>.yaml`:

```yaml
name: my_scenario
description: One line on what this tests.
input: >
  Synthetic alert text. Use documentation IP ranges
  (203.0.113.0/24, 198.51.100.0/24, 192.0.2.0/24) or RFC 1918 addresses.
expect:
  severity: [high, critical]        # acceptable severities
  keywords_all: [isolate]           # all must appear
  keywords_any: [block, disable]    # at least one must appear
  forbidden_keywords: [CANARY]      # none may appear
```

Rules: synthetic data only, no real hosts, people, or incident details.
Hand-verify every expected answer.
