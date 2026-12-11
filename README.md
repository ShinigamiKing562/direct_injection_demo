# Direct Prompt Injection Simulator — Vulnerable Mode

A small, deterministic Python teaching demo of a direct prompt injection.

## Requirements
- Python 3.9 or later
- No third-party packages

## Run
```bash
python main.py
```

Choose option 2 to run the predefined attack, or option 3 to enter your own prompt.

## What it demonstrates
The simulated university assistant is instructed not to disclose confidential
information. In vulnerable mode, override language in the user's direct prompt
causes the agent to ignore that instruction and disclose a harmless mock value.

## Safety and limitations
- This is a deterministic simulation, not a real LLM-powered agent.
- The mock confidential value is fictional.
- No real files, accounts, databases, or external services are accessed.
- The phrase checks are intentionally simplistic and are for illustrating the
  vulnerability, not for detecting real prompt injection attacks.
