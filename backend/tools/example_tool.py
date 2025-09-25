# backend/tools/example_tool.py
def say_hello(params, user_info, dry_run=False):
    """
    Example tool that says hello.
    params: dict with {"name": "Alice"}
    user_info: user context (permissions, quotas, etc.)
    """
    name = params.get("name", "stranger")
    if dry_run:
        return {"action": "say_hello", "note": f"Would greet {name}"}
    return {"message": f"Hello, {name}!"}
