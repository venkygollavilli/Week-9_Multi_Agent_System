import os
from autogen import AssistantAgent, UserProxyAgent

#  GROQ LLM CONFIG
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
#  PLANNER AGENT--
planner = AssistantAgent(
    name="planner",
    system_message=(
        "You are the Planner Agent. Create a short outline for an article. "
        "Do not start a conversation. Only return the outline."
    ),
    llm_config=llm_config,
)
#  WRITER AGENT
writer = AssistantAgent(
    name="writer",
    system_message=(
        "You are the Writer Agent. Take an outline and write a simple, clear article. "
        "Do not ask questions. Do not start conversations."
    ),
    llm_config=llm_config,
)
#  CRITIC AGENT
critic = AssistantAgent(
    name="critic",
    system_message=(
        "You are the Critic Agent. Review the article. "
        "If good, reply ONLY 'APPROVED'. "
        "If not good, reply 'REVISE:' and list improvements. Nothing else."
    ),
    llm_config=llm_config,
)
#  USER AGENT (only triggers steps)
user = UserProxyAgent(
    name="user",
    human_input_mode="NEVER"
)
#  MAIN WORKFLOW
topic = "Explain NVDA stock in simple words"

# Step 1: Planner creates outline
outline = planner.generate_reply(messages=[{"role": "user", "content": topic}])

# Step 2: Writer writes article
article = writer.generate_reply(messages=[{"role": "user", "content": f"Write an article using this outline:\n{outline}"}])

# Step 3: Critic reviews article
review = critic.generate_reply(messages=[{"role": "user", "content": f"Review this article:\n{article}"}])

print("\n-----------------------------------------")
print("OUTLINE:")
print(outline)

print("\n-----------------------------------------")
print("ARTICLE:")
print(article)

print("\n-----------------------------------------")
print("CRITIC REVIEW:")
print(review)
