# Setup notes (sanitized)

Do not put real IPs, hostnames, account IDs, or keys in this file.

- Platform: AWS instance running RHEL AI
- Model server: Ollama (confirm model tag with `ollama list`)
- Access: SSH tunnel, e.g. `ssh -L 11434:localhost:11434 <user>@<instance>`
- Keep port 11434 closed in the security group, or restrict it to your own IP
- Run Ollama as a service: `systemctl status ollama`

## Running tests
1. Open the SSH tunnel (or run the harness on the instance itself)
2. `cp config.example.yaml config.yaml` and set the model tag
3. `python -m src.runner` or `IR_LIVE=1 pytest -m live`
