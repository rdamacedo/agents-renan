# Project Overview

> Source: README.md

# Local Autonomous Agent

This project runs a local autonomous agent using an open-source LLM via **Ollama**, LangChain, and Python.

It has full capabilities to interact with:
- **Local Shell** (can execute commands like `aws`, `kubectl`, etc.)
- **Web Scraping** (can read blog posts and summarize content)
- **Local File System** (updates your local knowledge base)

## Requirements
- Python 3.9+
- [Ollama](https://ollama.com/) running locally. Wait for `ollama run llama3.2` or replace `model="llama3.2:latest"` in `main.py` to your preferred model.
- Active AWS/Kubernetes configuration (`aws configure`, `kubectl kubeconfig` points to your EKS cluster).

## Setup
1. Install necessary system packages via Homebrew (macOS):
   ```bash
   brew install python@3.11 awscli kubernetes-cli
   brew install --cask ollama
   ```

2. Ensure the Ollama app is running, then download your preferred base models:
   ```bash
   # Default fast model
   ollama pull llama3.2
   
   # Best small coder
   ollama pull qwen2.5-coder:7b
   
   # DeepSeek Coder 
   ollama pull deepseek-coder-v2

   # Google's MoE Model (Very efficient locally)
   ollama pull gemma4
   ```

3. Create a virtual environment and install dependencies:
   ```bash
   # Use python3.11 explicitly to avoid breaking async frameworks on Mac
   python3.11 -m venv venv
   
   # Activate the environment (do this every time you open a new terminal)
   source venv/bin/activate
   
   # Now install the packages
   pip install -r requirements.txt
   ```

4. Run the Agent UI:
   ```bash
   # Make sure your virtual environment is active, then run:
   chainlit run ui.py -w
   ```

## Agent Behavior
Based on your system prompt located in `system_prompt.txt`, the LLM operates with rules constraint:
- Requires user affirmation before running critical shell commands (`y/n`).
- Updates your `~/Documents/KnowledgeBase/vault.md`.
- Works autonomously utilizing `LangChain` tools matching your prompt directives.