import os
import json
from pyee import EventEmitter
from openai import OpenAI
from config import OPENROUTER_API_KEY, DEFAULT_MODEL
from typing import List, Dict, Any, Callable
import logging

logger = logging.getLogger(__name__)

class AIAgent(EventEmitter):
    """
    Modular Agent Architecture (Based on OpenRouter Skills: SKILL.md)
    Handles:
    - Event-driven patterns (thinking, tool:call, item:update)
    - OpenRouter API directly with attribution
    - Multi-turn conversation management
    """
    def __init__(self, 
                 model: str = DEFAULT_MODEL, 
                 system_prompt: str = "",
                 site_url: str = "https://crowdwisdomtrading.ai",
                 site_name: str = "CrowdWisdomTrading"):
        super().__init__()
        self.model = model
        self.system_prompt = system_prompt
        self.messages = []
        if system_prompt:
            self.messages.append({"role": "system", "content": system_prompt})
        
        # Initialize OpenAI client for OpenRouter
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=OPENROUTER_API_KEY,
            default_headers={
                "HTTP-Referer": site_url,
                "X-OpenRouter-Title": site_name,
            }
        )
        # Register default tools logic
        self.tools = []
        self.tool_handlers = {}

    def add_tool(self, tool_schema: Dict[str, Any], execute_fn: Callable):
        """
        Register a tool based on OpenRouter/OpenAI schema.
        """
        self.tools.append({"type": "function", "function": tool_schema})
        self.tool_handlers[tool_schema["name"]] = execute_fn

    def send_message(self, content: str):
        """
        Equivalent to the OpenRouter SDK `send` method.
        Fires lifecycle events:
        - thinking:start
        - tool:call
        - item:update
        - thinking:end
        """
        self.emit("thinking:start")
        self.messages.append({"role": "user", "content": content})
        
        try:
            # We enable tools only if any are registered
            kwargs = {
                "model": self.model,
                "messages": self.messages
            }
            if self.tools:
                kwargs["tools"] = self.tools
                kwargs["tool_choice"] = "auto"

            response = self.client.chat.completions.create(**kwargs)
            choice = response.choices[0]
            
            # Handle tool calls (OpenAI/OpenRouter format)
            if choice.message.tool_calls:
                for tool_call in choice.message.tool_calls:
                    self.emit("tool:call", tool_call.function.name, tool_call.function.arguments)
                    
                    # Execute tool handler
                    handler = self.tool_handlers.get(tool_call.function.name)
                    if handler:
                        args = json.loads(tool_call.function.arguments)
                        result = handler(**args)
                        self.emit("tool:result", tool_call.function.name, result)
                        
                        # Add tool interaction to message history
                        self.messages.append(choice.message) # assistant message with tool calls
                        self.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(result)
                        })
                        
                        # Recursive call to handle tool result (re-prompt model)
                        return self.send_message("Please summarize the tool results.")
            
            # Standard chat reply
            reply = choice.message.content
            self.messages.append({"role": "assistant", "content": reply})
            self.emit("item:update", reply)
            self.emit("thinking:end")
            return reply

        except Exception as e:
            logger.error(f"Error in send_message: {e}")
            self.emit("error", str(e))
            return f"Error: {e}"

    def chat(self, message: str) -> str:
        """Alias for send_message to maintain compatibility."""
        return self.send_message(message)

# Simple Example Usage
if __name__ == "__main__":
    agent = AIAgent(system_prompt="You are a helpful research assistant.")
    
    @agent.on("thinking:start")
    def on_think():
        # print("Agent is thinking...")
        pass
        
    @agent.on("item:update")
    def on_update(content):
        # print(f"Update: {content}")
        pass
        
    # Example chat
    # result = agent.send_message("What are the top 3 prediction markets?")
