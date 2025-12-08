# day3_sim.py -- simulate Planner/Writer/Critic locally
def planner(topic):
    return [
        "1. Intro: what the topic means",
        "2. Background",
        "3. Key ideas",
        "4. Example",
        "5. Conclusion"
    ]

def writer(outline):
    # naive writer: expand each bullet to a paragraph
    paragraphs = []
    for item in outline:
        heading = item.split(":",1)[0]
        body = f"This is a paragraph for {heading}. It explains {item}."
        paragraphs.append((heading, body))
    # assemble article
    article = "\n\n".join([f"# {h}\n{b}" for h,b in paragraphs])
    return article

def critic(article):
    # naive critic: ask for one revision if 'Example' heading missing content
    if "Example" in article:
        return {
            "ISSUES": ["Example section is short."],
            "SUGGESTIONS": [("Example paragraph", "Please expand example with a short real-world case.")],
            "VERDICT": "REVISE"
        }
    else:
        return {"ISSUES": [], "SUGGESTIONS": [], "VERDICT": "APPROVE"}

def run(topic, max_revisions=3):
    outline = planner(topic)
    draft = writer(outline)
    for i in range(max_revisions):
        review = critic(draft)
        print(f"Round {i+1} Critic verdict:", review["VERDICT"])
        if review["VERDICT"] == "APPROVE":
            return draft, review
        # naive apply suggestion: append suggestion to end
        for _, new_text in review["SUGGESTIONS"]:
            draft += "\n\n" + new_text
    return draft, {"VERDICT":"STOP_AND_MANUAL_REVIEW"}

if __name__ == "__main__":
    topic = "NVDA stock for beginners"
    final, review = run(topic)
    print("\nFINAL DRAFT:\n", final)
    print("\nFINAL REVIEW:\n", review)
