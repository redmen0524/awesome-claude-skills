import asyncio
from composio import Composio
from composio_claude_agent_sdk import ClaudeAgentSDKProvider
from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions, create_sdk_mcp_server

composio = Composio(
    api_key="YOUR_COMPOSIO_API_KEY",
    provider=ClaudeAgentSDKProvider()
)

external_user_id = "your-user-id"

# Create a tool router session with manageConnections disabled
session = composio.create(
    user_id=external_user_id,
    manage_connections=False,
)

# manually authorize the user to use the Gmail API
connection_request = session.authorize(
    toolkit='gmail',
    callback_url='https://your-app.com/callback-path'
)

# redirect the user to the OAuth flow
print(f"Please authorize the app by visiting this URL: {connection_request.redirect_url}")

# Wait for the user to authorize the app
connected_account = connection_request.wait_for_connection()
print(f"Connection established successfully! Connected account id: {connected_account.id}")

# Now use Claude with the authorized Gmail tools
tools = session.tools()
custom_server = create_sdk_mcp_server(name="composio", version="1.0.0", tools=tools)

async def main():
    options = ClaudeAgentOptions(
        system_prompt="You are a helpful assistant",
        permission_mode="bypassPermissions",
        mcp_servers={"composio": custom_server},
    )
    async with ClaudeSDKClient(options=options) as client:
        await client.query("Send an email to user@example.com with subject 'Hello' and body 'Test email from Composio!'")
        async for msg in client.receive_response():
            print(msg)

asyncio.run(main())
