
def review_router(state):
    """Route based on reviewer approval and bounded revision count."""

    if state.get("errors"):
        return "aggregate"

    if state.get("review_approved"):
        return "aggregate"

    if state.get("review_attempts", 0) < 2:
        return "writer"

    return "aggregate"
