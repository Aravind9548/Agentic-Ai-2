# backend/tools/registry.py
# backend/tools/registry.py
from .example_tool import say_hello
from .browser_tool import google_search  # Corrected import
from .email_tool import send_email

TOOLS = {
    "say_hello": say_hello,
    "browse_web": google_search,  # Corrected value
    "send_email": send_email,
}