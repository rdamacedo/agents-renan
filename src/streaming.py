"""Agent streaming execution with tool visualization and JSON fallback."""

import json
import time

import chainlit as cl


async def run_agent(agent, config, user_message: str, thinking_msg):
    """Stream agent execution, showing tool steps and flushing tokens in 300 ms bursts."""
    tool_steps = {}
    answer_parts = []
    last_flush = 0.0
    answering = False

    # If resuming from an old thread, prepend the conversation history
    # so the agent has full context.  Cleared after first use (checkpointer takes over).
    resumed = cl.user_session.get("resumed_history") or []
    messages = resumed + [("user", user_message)]
    if resumed:
        cl.user_session.set("resumed_history", None)

    async for event in agent.astream_events(
        {"messages": messages},
        config=config,
        version="v2",
    ):
        kind = event["event"]

        # -- Tool call started: show a step
        if kind == "on_tool_start":
            tool_name = event.get("name", "tool")
            tool_input = event.get("data", {}).get("input", "")
            run_id = event["run_id"]

            thinking_msg.content = f"⏳ *Using {tool_name}…*"
            await thinking_msg.update()

            step = cl.Step(name=f"🔧 {tool_name}", type="tool")
            step.input = str(tool_input)
            await step.send()
            tool_steps[run_id] = step

        # -- Tool call finished: update the step with output
        elif kind == "on_tool_end":
            run_id = event["run_id"]
            if run_id in tool_steps:
                step = tool_steps[run_id]
                output = event.get("data", {}).get("output", "")
                output_str = str(output) if output else "(no output)"
                if len(output_str) > 3000:
                    output_str = output_str[:3000] + "\n\n*(truncated for display)*"
                step.output = output_str
                await step.update()

            thinking_msg.content = "⏳ *Thinking…*"
            await thinking_msg.update()

        # -- LLM streaming tokens: flush in 300 ms bursts
        elif kind == "on_chat_model_stream":
            chunk = event.get("data", {}).get("chunk")
            if chunk and hasattr(chunk, "content") and chunk.content:
                if not answering:
                    answering = True
                    thinking_msg.content = ""
                answer_parts.append(chunk.content)
                now = time.monotonic()
                if now - last_flush >= 0.3:
                    thinking_msg.content = "".join(answer_parts)
                    await thinking_msg.update()
                    last_flush = now

    full_text = "".join(answer_parts).strip()

    # Detect raw JSON tool call (model failed to use native function calling)
    if (full_text.startswith("{")
        and '"name"' in full_text
        and ('"arguments"' in full_text or '"parameters"' in full_text)):
        try:
            call = json.loads(full_text)
            tool_name = call.get("name", "")
            tool_args = call.get("arguments") or call.get("parameters", {})
            if isinstance(tool_args, str):
                tool_args = json.loads(tool_args)

            all_tools = cl.user_session.get("all_tools", [])
            tool_fn = next((t for t in all_tools if t.name == tool_name), None)

            if tool_fn:
                print(f"[!] Fallback: executing {tool_name} from raw JSON")
                thinking_msg.content = f"⏳ *Using {tool_name}…*"
                await thinking_msg.update()

                if hasattr(tool_fn, 'coroutine') and tool_fn.coroutine:
                    result = await tool_fn.coroutine(**tool_args) if len(tool_args) > 1 or not tool_args else await tool_fn.coroutine(next(iter(tool_args.values())))
                else:
                    result = await tool_fn.ainvoke(tool_args)

                result_str = str(result)

                step = cl.Step(name=f"🔧 {tool_name}", type="tool")
                step.input = str(tool_args)
                step.output = result_str[:3000] if len(result_str) > 3000 else result_str
                await step.send()

                full_text = result_str[:4000]
            else:
                print(f"[!] Fallback: tool '{tool_name}' not found")
        except (json.JSONDecodeError, StopIteration, Exception) as e:
            print(f"[!] Fallback parser error: {e}")

    thinking_msg.content = full_text if full_text else "(no response)"
    await thinking_msg.update()
