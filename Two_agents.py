import os
import autogen
from autogen import AssistantAgent, UserProxyAgent
from autogen.coding import LocalCommandLineCodeExecutor

# -------------------------
# Groq LLM config
# -------------------------
llm_config = {
    "config_list": [
        {
            "api_type": "groq",
            "model": "llama-3.1-8b-instant",
            "api_key": os.environ["GROQ_API_KEY"],
            "base_url": "https://api.groq.com",
        }
    ]
}

assistant = AssistantAgent(
    "assistant",
    llm_config=llm_config,
    system_message="""
You are a Python data assistant.

RULES:
- Always save plots using plt.savefig("stock_plot.png") — never use plt.show().
- After generating the Python code ONCE, STOP responding.
- Do NOT ask user to execute again.
- Do NOT request modifications.
Only return Python code ONE time.
"""
)

executor = LocalCommandLineCodeExecutor(work_dir="coding")

user = UserProxyAgent(
    "user",
    code_execution_config={"executor": executor},
    human_input_mode="NEVER",
    max_consecutive_auto_reply=1    # Only allow 1 assistant response
)

user.initiate_chat(
    assistant,
    message="Plot the YTD price chart of NVDA and TSLA stocks."
)
