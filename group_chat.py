# group_chat.py
#Manual orchestration of Planner/Writer/Critic agents in a group chat style,pipeline.
import os
import json
import time
from autogen import AssistantAgent

# Configure LLM (Groq)
llm_config = {
    "config_list": [
        {
            "api_type": "groq",
            # pick the model you prefer; previous steps used "llama-3.1-8b-instant"
            "model": "llama-3.1-8b-instant",
            "api_key": os.getenv("GROQ_API_KEY"),
            "base_url": "https://api.groq.com",
        }
    ]
}
# Agent System Messages
planner_sys = """
You are Planner. INPUT: a user topic. OUTPUT: a short numbered outline (4-8 items).
Rules: Return only the outline. Do NOT ask follow-ups, do NOT start a conversation.
Example:
1. Intro: ...
2. Background: ...
3. Key points: ...
4. Conclusion: ...
"""

writer_sys = """
You are Writer. INPUT: a numbered outline. OUTPUT: a draft article using the outline headings.
Rules: Write clear paragraphs under each heading. Target ~400-800 words. Do NOT ask follow-ups.
Always return only the article text.
"""

critic_sys = """
You are Critic. INPUT: a draft article. OUTPUT: a short review in this exact format:
ISSUES:
- <bullet points, max 6>
SUGGESTIONS:
- <quote -> replacement lines>
VERDICT: APPROVE or REVISE
Rules: Be specific. If minor issues only, VERDICT must be APPROVE with 0-2 polishing suggestions.
If major problems, VERDICT must be REVISE and include actionable suggestions.
Return nothing else.
"""
# Create Agents
planner = AssistantAgent(name="planner", system_message=planner_sys, llm_config=llm_config)
writer = AssistantAgent(name="writer", system_message=writer_sys, llm_config=llm_config)
critic = AssistantAgent(name="critic", system_message=critic_sys, llm_config=llm_config)

# Helper: call agent safely
def call_agent(agent, prompt_text, attempt=1):
    """
    Call agent.generate_reply with a single user message and return string content.
    Retries once on transient errors (brief sleep).
    """
    # Prepare simple message structure expected previously in your env
    messages = [{"role": "user", "content": prompt_text}]
    try:
        resp = agent.generate_reply(messages=messages)
        # 'resp' is usually a dict-like object with 'content' key (as you saw earlier)
        if isinstance(resp, dict) and "content" in resp:
            return resp["content"]
        # if it's plain text
        return str(resp)
    except Exception as e:
        # transient handling: rate limit or network hiccup
        if attempt <= 2:
            print(f"[WARN] Agent call failed ({e}), retrying after 2s...")
            time.sleep(2)
            return call_agent(agent, prompt_text, attempt + 1)
        # bubble up after retry
        raise

# Orchestration: Group-chat style
def run_group_chat(topic, max_revision_rounds=3, verbose=True):
    transcript = []
    log = {}

    # 1) Planner: produce outline
    if verbose: print("\n[Planner] creating outline...")
    outline_prompt = topic
    outline = call_agent(planner, outline_prompt)
    transcript.append({"speaker": "planner", "text": outline})
    log["outline"] = outline
    if verbose:
        print("\n--- OUTLINE ---")
        print(outline)

    # 2) Writer: produce first draft
    if verbose: print("\n[Writer] creating draft from outline...")
    writer_prompt = f"Write an article based on this outline:\n\n{outline}"
    draft = call_agent(writer, writer_prompt)
    transcript.append({"speaker": "writer", "text": draft})
    log["drafts"] = [draft]
    if verbose:
        print("\n--- DRAFT v1 ---")
        print(draft[:1000] + ("..." if len(draft) > 1000 else ""))

    # 3) Critic loop
    for round_idx in range(1, max_revision_rounds + 1):
        if verbose: print(f"\n[Critic] reviewing draft (round {round_idx}) ...")
        critic_prompt = f"Review this article and return ISSUES, SUGGESTIONS, VERDICT in the expected format:\n\n{draft}"
        critique = call_agent(critic, critic_prompt)
        transcript.append({"speaker": "critic", "text": critique})
        if verbose:
            print("\n--- CRITIC ---")
            print(critique)

        # Parse verdict (simple, robust parse)
        verdict = "REVISE"
        # look for 'VERDICT:' line
        for line in critique.splitlines():
            if "VERDICT:" in line.upper():
                # take last token
                verdict = line.split(":")[-1].strip().upper()
                break
            # acceptance short forms
            if line.strip().upper() == "APPROVED" or line.strip().upper() == "APPROVE":
                verdict = "APPROVE"
                break

        if verdict in ("APPROVE", "APPROVED"):
            if verbose: print("\n[Flow] Critic approved the article. Stopping revisions.")
            log["final_review"] = critique
            log["final_article"] = draft
            return {"status": "APPROVED", "transcript": transcript, "log": log}

        # If revise, extract suggestions and instruct writer to revise.
        # Naive approach: send the critic text as "apply these suggestions"
        if verbose: print("\n[Writer] applying Critic suggestions...")
        writer_rev_prompt = f"The critic asked for revisions:\n\n{critique}\n\nPlease produce a revised draft based on these suggestions. Here is the current draft:\n\n{draft}"
        draft = call_agent(writer, writer_rev_prompt)
        transcript.append({"speaker": "writer", "text": draft})
        log["drafts"].append(draft)
        if verbose:
            print(f"\n--- DRAFT v{round_idx + 1} ---")
            print(draft[:1000] + ("..." if len(draft) > 1000 else ""))

    # Reached revision limit
    if verbose: print("\n[Flow] Reached max revision rounds. Returning STOP_AND_MANUAL_REVIEW")
    return {"status": "STOP_AND_MANUAL_REVIEW", "transcript": transcript, "log": log}

# Run if main
if __name__ == "__main__":
    topic = "Explain NVDA stock in simple words for beginners"
    result = run_group_chat(topic, max_revision_rounds=3, verbose=True)

    # Save transcript and final article
    with open("group_chat.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(result["status"])
    print("Transcript saved to group_chat.json")
