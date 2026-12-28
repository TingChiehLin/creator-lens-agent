def run_agent(topic: str):
    return {
        "topic": topic,
        "recommendations": [
            f"{topic} for beginners",
            f"{topic} complete tutorial",
            f"{topic} common mistakes"
        ]
    }