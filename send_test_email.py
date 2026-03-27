"""
Send a test email using Composio + Claude Agent SDK.

Usage:
    pip install composio-core composio-claude-agent-sdk claude-agent-sdk
    python send_test_email.py
"""

import asyncio
import os
from composio import Composio
from composio_claude_agent_sdk import ClaudeAgentSDKProvider
from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions, create_sdk_mcp_server

COMPOSIO_API_KEY = os.environ.get("COMPOSIO_API_KEY", "ak_LIRLsMF1oQrp2EdDxmle")
RECIPIENT_EMAIL = "redmen0524@gmail.com"

composio = Composio(
    api_key=COMPOSIO_API_KEY,
    provider=ClaudeAgentSDKProvider()
)

session = composio.create(user_id="redmen0524")

# Authorize Gmail if not already connected
connection_request = session.authorize(
    toolkit="gmail",
    callback_url="https://platform.composio.dev/callback"
)

if connection_request.redirect_url:
    print(f"\nAuthorize Gmail by visiting:\n{connection_request.redirect_url}\n")
    input("Press Enter once you've authorized...")

connected_account = connection_request.wait_for_connection()
print(f"Gmail connected! Account ID: {connected_account.id}")

tools = session.tools()
custom_server = create_sdk_mcp_server(name="composio", version="1.0.0", tools=tools)


async def main():
    options = ClaudeAgentOptions(
        system_prompt="You are a helpful assistant that can send emails.",
        permission_mode="bypassPermissions",
        mcp_servers={"composio": custom_server},
    )
    async with ClaudeSDKClient(options=options) as client:
        await client.query(
            f"Send a test email to {RECIPIENT_EMAIL} with subject 'Test Email from Claude' "
            f"and body 'Hello! This is a test email sent via Claude + Composio. Everything is working correctly!'"
        )
        async for msg in client.receive_response():
            print(msg)


asyncio.run(main())
