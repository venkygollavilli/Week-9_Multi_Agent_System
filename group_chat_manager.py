# group_chat_manager.py
import os
import json
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# GROQ LLM CONFIG
llm_config = {
    "config_list": [
        {
            "api_type": "groq",
            "model": "llama-3.1-8b-instant",
            "api_key": os.getenv("GROQ_API_KEY"),
            "base_url": "https://api.groq.com",
        }
    ]
}
# PLANNER AGENT
planner = AssistantAgent(
    name="Planner",
    system_message=(
        "You are the Planner Agent. "
        "INPUT: a topic. OUTPUT: a short numbered outline (4–6 points). "
        "Do not ask questions. Do not start a conversation. "
        "Return ONLY the outline."
    ),
    llm_config=llm_config,
)
# WRITER AGENT
writer = AssistantAgent(
    name="Writer",
    system_message=(
        "You are the Writer Agent. "
        "INPUT: an outline. OUTPUT: a simple, clear article based on that outline. "
        "Do not ask questions. Do not start a conversation. "
        "Return ONLY the article text."
    ),
    llm_config=llm_config,
)
# CRITIC AGENT
critic = AssistantAgent(
    name="Critic",
    system_message=(
        "You are the Critic Agent. "
        "INPUT: an article. "
        "If the article is good, reply ONLY: APPROVED. "
        "If it needs improvements, reply: REVISE: <feedback>. "
        "Do not return anything else."
    ),
    llm_config=llm_config,
)
# USER AGENT (TRIGGER ONLY, NOT IN GROUPCHAT)
user = UserProxyAgent(
    name="User",
    human_input_mode="NEVER",
)
# GROUP CHAT SETUP
#   IMPORTANT: Only AI agents go in `agents` list.
groupchat = GroupChat(
    agents=[planner, writer, critic],
    messages=[],
    max_round=6,                      # keep small to avoid long loops
    speaker_selection_method="round_robin",  # Planner -> Writer -> Critic -> repeat
)

manager = GroupChatManager(
    groupchat=groupchat,
    llm_config=llm_config,
)
# START GROUP CHAT
TOPIC = "Explain NVDA stock in simple words for beginners"

user.initiate_chat(
    manager,
    message=TOPIC,
)
# DEBUG: PRINT FINAL CONVERSATION
print("\n--- FINAL GROUP CHAT MESSAGES ---")
for msg in groupchat.messages:
    role = msg.get("role", "unknown")
    content = msg.get("content", "")
    print(f"{role.upper()}:\n{content}\n")

# SAVE DEBUG LOG TO FILE (FOR DAY-4 REPORT)
debug_log = {
    "topic": TOPIC,
    "messages": groupchat.messages,
}

with open("groupchat_manager_log.json", "w", encoding="utf-8") as f:
    json.dump(debug_log, f, indent=2, ensure_ascii=False)

print("\n Day-4 Group Chat Debug Log Saved Successfully!")
print(" File Name: groupchat_manager_log.json")
