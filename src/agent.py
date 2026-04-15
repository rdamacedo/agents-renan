"""Agent factory, model routing, and system prompt loading."""

import os
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent

# All available models — add new ones here and they're available everywhere.
MODELS = {
    "llama3.2": "llama3.2:latest",
    "qwen2.5-coder": "qwen2.5-coder:7b",
    "deepseek-coder-v2": "deepseek-coder-v2",
    "gemma4": "gemma4",
    "codellama": "codellama:13b",
    "mistral": "mistral:7b",
    "phi4": "phi4:14b",
    "qwen3": "qwen3:8b",
}

# Cost-aware model routing: persona → preferred model tier
MODEL_ROUTING = {
    "default": "cheap",
    "secretary": "cheap",
    "software_architect": "expensive",
    "planner": "expensive",
    "personal_trainer": "cheap",
}

MODEL_TIERS = {
    "cheap": "gemma4",
    "expensive": "gemma4",
}


def get_auto_model(persona: str) -> str:
    """Return the model name for a persona based on cost-aware routing."""
    tier = MODEL_ROUTING.get(persona, "cheap")
    return MODEL_TIERS[tier]


def load_system_prompt(persona="default"):
    filepath = (
        f"personas/{persona}.txt" if persona != "default" else "system_prompt.txt"
    )
    try:
        with open(filepath, "r") as f:
            prompt = f.read()
    except FileNotFoundError:
        prompt = "You are a helpful AI assistant."
    return prompt


def create_agent(persona, model_name, tools, checkpointer=None):
    print(f"[*] Spinning up subagent: {persona} (Model: {model_name})")
    llm = ChatOllama(
        model=model_name,
        temperature=0,
        num_ctx=8192,
        num_predict=1024,
        keep_alive="30m",
        timeout=120,
    )
    system_prompt = load_system_prompt(persona)
    return create_react_agent(
        llm, tools, prompt=system_prompt, checkpointer=checkpointer
    )
