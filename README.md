# Azure AI Foundry Customer Service Chatbot

A command-line chatbot powered by Azure AI Foundry (Agent API) with Azure Function integration for warranty checking.

## Features

- 🤖 **Azure AI Foundry Agent** - Uses advanced AI agent capabilities
- 🔧 **Azure Function Integration** - Check warranty via `check_warranty` endpoint
- 💬 **Command-Line Interface** - Simple and intuitive CLI
- 🔄 **Conversation Management** - Maintains conversation context
- 🎯 **Customer Service Focus** - Designed for customer support scenarios

## Prerequisites

- Python 3.8 or higher
- Azure subscription with AI Foundry access
- Azure Function App: `ascendion-team10`
- Agent ID configured in Azure AI Foundry

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Update your `.env` file with the following variables:

```env
# Required: Your Azure AI Foundry Agent ID
agent_id="asst_aqaOxknu4ouoYBFQYUe2MbPD"

# Optional: Azure AI Project Connection String (if using AI Projects SDK)
PROJECT_CONNECTION_STRING="your-project-connection-string"

# Optional: If using direct OpenAI SDK
AZURE_OPENAI_API_KEY="your-api-key"
AZURE_OPENAI_ENDPOINT="https://your-endpoint.openai.azure.com/"

# Optional: Azure Function Configuration
AZURE_FUNCTION_URL="https://ascendion-team10.azurewebsites.net/api/check_warranty"
AZURE_FUNCTION_KEY="your-function-key"
```

### 3. Azure Authentication

The chatbot uses `DefaultAzureCredential` for authentication. You can authenticate using:

```bash
# Option 1: Azure CLI
az login

# Option 2: Environment variables
# Set AZURE_TENANT_ID, AZURE_CLIENT_ID, AZURE_CLIENT_SECRET

# Option 3: Managed Identity (if running in Azure)
```

## Usage

### Start the Chatbot

```bash
python chatbot.py
```

### Commands

- **Chat**: Just type your message and press Enter
- **New conversation**: Type `new` to start fresh
- **Exit**: Type `quit`, `exit`, or `q` to close

### Example Conversations

```
👤 You: Hello, I need help with my product

🤖 Agent: Hello! I'm your customer service assistant. How can I help you today?

👤 You: I want to check warranty for product ABC123 for customer John Doe

🤖 Agent: Let me check that warranty information for you...
[Calls Azure Function]
Product ABC123 for customer John Doe has warranty status: [status details]
```

## Architecture

```
┌─────────────────┐
│   Command Line  │
│    Interface    │
└────────┬────────┘
         │
         v
┌─────────────────┐
│  chatbot.py     │
│  (Main Logic)   │
└────────┬────────┘
         │
         ├──────────────────┐
         │                  │
         v                  v
┌──────────────────┐  ┌──────────────────┐
│  Azure AI        │  │  Azure Function  │
│  Foundry Agent   │  │  (check_warranty)│
└──────────────────┘  └──────────────────┘
```

## Azure Function Tool

The chatbot integrates with an Azure Function that provides warranty checking:

- **Function App**: `ascendion-team10`
- **Endpoint**: `check_warranty`
- **Input Parameters** (JSON):
  - `ProductID` (required): Product identifier
  - `CustomerName` (required): Name of the customer
- **Output** (JSON):
  - `ProductID`: Product identifier
  - `CustomerName`: Customer name
  - `WarrantyStatus`: Warranty status information

The agent automatically calls this function when users ask about warranty information.

## Troubleshooting

### "agent_id not found in .env file"
- Ensure `.env` file exists in the project root
- Verify `agent_id` is correctly set

### Authentication Errors
- Run `az login` to authenticate with Azure
- Verify your Azure subscription has access to AI Foundry

### Azure Function Not Responding
- Check `AZURE_FUNCTION_URL` is correct
- Verify function key if required
- Ensure the function app is running

### No Response from Agent
- Verify the agent ID is correct in Azure AI Foundry portal
- Check agent has proper instructions and model deployment
- Review Azure AI Foundry agent configuration

## Development

### Project Structure

```
.
├── chatbot.py           # Main chatbot application
├── requirements.txt     # Python dependencies
├── .env                # Environment configuration
└── README.md           # This file
```

### Extending the Chatbot

To add more Azure Functions:

1. Define the function tool in `setup_tools()`
2. Add handler in `handle_tool_calls()`
3. Create the Azure Function caller method

Example:

```python
# Add to setup_tools()
new_function = FunctionTool(
    name="new_function",
    description="Description of what it does",
    parameters={...}
)
self.tools.add(new_function)
```

## License

MIT License

## Support

For issues or questions:
- Check Azure AI Foundry documentation
- Review Azure Functions logs
- Verify agent configuration in Azure portal

