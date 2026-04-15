"""Backward-compatible re-exports — new code should import from src.agent."""

from src.agent import (  # noqa: F401
    MODELS,
    MODEL_ROUTING,
    MODEL_TIERS,
    get_auto_model,
    load_system_prompt,
    create_agent,
)
from langchain_core.tools import Tool
from tools import discover_tools

def main():
    print("Welcome to the Modular Local Autonomous Agent!\n")
    
    print("Select a Model:")
    model_list = list(MODELS.items())
    for i, (label, model_tag) in enumerate(model_list, 1):
        print(f"{i}. {model_tag} ({label})")
    print(f"{len(model_list) + 1}. Custom (type your own)")
    
    model_choice = input(f"Enter choice (1-{len(model_list) + 1}): ")
    try:
        idx = int(model_choice) - 1
        if 0 <= idx < len(model_list):
            model_name = model_list[idx][1]
        elif idx == len(model_list):
            model_name = input("Enter exact Ollama model name: ")
        else:
            model_name = model_list[0][1]
    except ValueError:
        model_name = model_list[0][1]

    print("\\nSelect the Main Persona:")
    print("1. Default (DevOps & General)")
    print("2. Software Architect")
    print("3. Executive Secretary")
    
    choice = input("Enter choice (1-3): ")
    persona = "default"
    if choice == "2":
        persona = "software_architect"
    elif choice == "3":
        persona = "secretary"
    
    # Base tools available to agents
    base_tools = discover_tools()
    
    # Subagent Tool! This allows the main agent to delegate tasks to another persona.
    def call_subagent(task_description: str) -> str:
        """Call a specialized Software Architect subagent to help with a task."""
        subagent = create_agent("software_architect", model_name, base_tools)
        response_state = subagent.invoke({"messages": [("user", task_description)]})
        return response_state["messages"][-1].content

    subagent_tool = Tool(
        name="Ask_Software_Architect",
        func=call_subagent,
        description="Useful for when you need to delegate a complex software architecture or system design task to an expert subagent."
    )
    
    tools = base_tools + [subagent_tool]
    
    print(f"\\nInitializing target persona with Ollama ({model_name})...")
    main_agent = create_agent(persona, model_name, tools)
    
    print(f"\\n[MAIN AGENT READY] Type 'exit' or 'quit' to stop.\\n")
    while True:
        try:
            user_input = input("User: ")
            if user_input.lower() in ['exit', 'quit']:
                break
            
            response_state = main_agent.invoke({"messages": [("user", user_input)]})
            response = response_state["messages"][-1].content
            print(f"\\nAgent: {response}\\n")
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
