"""
Azure AI Foundry Agent-Based Customer Service Chatbot
With Azure Function Integration for Warranty Checking
"""

import os
import json
import time
from typing import List
from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential, AzureCliCredential
from azure.ai.projects.models import (
    FunctionTool,
    ToolSet,
    RequiredFunctionToolCall,
    ToolDefinition
)

# Load environment variables
load_dotenv()

# Configuration
AGENT_ID = os.getenv("agent_id")
PROJECT_CONNECTION_STRING = os.getenv("PROJECT_CONNECTION_STRING")
AZURE_FUNCTION_URL = os.getenv("AZURE_FUNCTION_URL", "https://ascendion-team10.azurewebsites.net/api/check_warranty")
AZURE_FUNCTION_KEY = os.getenv("AZURE_FUNCTION_KEY", "")
SUBSCRIPTION_ID= os.getenv("SUBSCRIPTION_ID", "")
RESOURCE_GROUP_NAME= os.getenv("RESOURCE_GROUP_NAME", "")
PROJECT_NAME =  os.getenv("PROJECT_NAME", "")


class CustomerServiceChatbot:
    """Azure AI Foundry Agent-based Chatbot with Azure Function integration"""
    
    def __init__(self):
        """Initialize the chatbot with Azure AI Project Client"""
        if not AGENT_ID:
            raise ValueError("agent_id not found in .env file")
        
        print("🤖 Initializing Customer Service Chatbot...")
        
        # Initialize AI Project Client
        if PROJECT_CONNECTION_STRING:
            self.client = AIProjectClient.from_connection_string(PROJECT_CONNECTION_STRING,AzureCliCredential())       
        self.agent_id = AGENT_ID
        self.thread_id = None
        self.functions = None
        self.setup_tools()
        
        print(f"✅ Connected to Agent: {self.agent_id}")
    



    def check_warranty_status(self, product_id: str, customer_name: str) -> str:
        """
        Check warranty status for a product and customer. Returns the warranty status for the given product ID and customer name.
        :param product_id: The product ID to check warranty for
        :param customer_name: The name of the customer who owns the product
        :return warranty status

        """
        import requests
        print("Retrieving warrabty status for",product_id,customer_name)
        
        try:
            headers = {
                "Content-Type": "application/json"
            }
            if AZURE_FUNCTION_KEY:
                headers["x-functions-key"] = AZURE_FUNCTION_KEY
            
            payload = {
                "ProductID": product_id,
                "CustomerName": customer_name
            }
            
            response = requests.post(
                AZURE_FUNCTION_URL,
                json=payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return str({
                    "error": f"Function returned status {response.status_code}",
                    "message": response.text
                })
        except Exception as e:
            return str({
                "error": "Failed to call Azure Function",
                "message": str(e)
            })
    

    def setup_tools(self):

        user_functions  = {self.check_warranty_status}
        self.functions = FunctionTool(functions=user_functions)
    

    def handle_tool_calls(self, tool_calls):
        """Handle tool calls from the agent"""
        tool_outputs = []
        
        for tool_call in tool_calls:
            if isinstance(tool_call, RequiredFunctionToolCall):
                function_name = tool_call.function.name
                
                if function_name == "check_warranty_status":
                    # Parse arguments
                    arguments = json.loads(tool_call.function.arguments)
                    product_id = arguments.get("product_id")
                    customer_name = arguments.get("customer_name")
                    
                    print(f"🔍 Checking warranty for Product: {product_id}, Customer: {customer_name}")
                    
                    # Call Azure Function
                    result = self.check_warranty_status(product_id, customer_name)
                    
                    tool_outputs.append({
                        "tool_call_id": tool_call.id,
                        "output": json.dumps(result)
                    })
        
        return tool_outputs
    
    def create_thread(self):
        """Create a new conversation thread"""
        try:
            thread = self.client.agents.create_thread()
            self.thread_id = thread.id
            print(f"💬 New conversation thread created: {self.thread_id}")
        except Exception as e:
            print(f"❌ Error creating thread: {e}")
            raise
    
    def send_message(self, user_message: str) -> str:
        """Send a message and get the response"""
        if not self.thread_id:
            self.create_thread()
        
        try:
            # Add user message to thread
            self.client.agents.create_message(
                thread_id=self.thread_id, # type: ignore
                role="user",
                content=user_message
            )
            
            # Run the agent
            if self.functions:
                run = self.client.agents.create_run(
                    thread_id=self.thread_id, # type: ignore
                    assistant_id=self.agent_id,
                    tools= self.functions.definitions
                )
            else:
                run = self.client.agents.create_run(
                    thread_id=self.thread_id, # type: ignore
                    assistant_id=self.agent_id
                )
            
            # Wait for completion and handle tool calls
            while run.status in ["queued", "in_progress", "requires_action"]:
                time.sleep(1)
                run = self.client.agents.get_run(
                    thread_id=self.thread_id, # type: ignore
                    run_id=run.id
                )
                
                # Handle tool calls if required
                if run.status == "requires_action":
                    tool_calls = run.required_action.submit_tool_outputs.tool_calls # type: ignore
                    tool_outputs = self.handle_tool_calls(tool_calls)
                    
                    # Submit tool outputs
                    run = self.client.agents.submit_tool_outputs_to_run( # type: ignore
                        thread_id=self.thread_id, # type: ignore
                        run_id=run.id,
                        tool_outputs=tool_outputs
                    )
            
            if run.status == "failed":
                return f"❌ Error: {run.last_error.message if run.last_error else 'Unknown error'}"
            
            # Get the latest message
            messages = self.client.agents.list_messages(thread_id=self.thread_id) # type: ignore
            
            # Find the latest assistant message
            for message in messages.data:
                if message.role == "assistant":
                    # Extract text content
                    for content in message.content:
                        if hasattr(content, 'text'):
                            return content.text.value # type: ignore
            
            return "No response received"
            
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def run(self):
        """Run the chatbot in command-line mode"""
        print("\n" + "="*60)
        print("🎯 Customer Service Chatbot - Powered by Azure AI Foundry")
        print("="*60)
        print("\nAvailable commands:")
        print("  - Type your message to chat")
        print("  - 'new' - Start a new conversation")
        print("  - 'quit' or 'exit' - Exit the chatbot")
        print("\nExample: 'Check warranty for product ABC123 for customer John Doe'")
        print("="*60 + "\n")
        
        while True:
            try:
                user_input = input("\n👤 You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Thank you for using Customer Service Chatbot. Goodbye!")
                    break
                
                if user_input.lower() == 'new':
                    self.thread_id = None
                    print("🔄 Starting new conversation...")
                    continue
                
                print("\n🤖 Agent: ", end="", flush=True)
                response = self.send_message(user_input)
                print(response)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")


def main():
    """Main entry point"""
    try:
        chatbot = CustomerServiceChatbot()
        chatbot.run()
    except Exception as e:
        import traceback
        print(traceback.format_exc())
        print(f"❌ Failed to initialize chatbot: {str(e)}")
        print("\nPlease ensure:")
        print("1. agent_id is set in .env file")
        print("2. Azure credentials are configured")
        print("3. All required packages are installed (pip install -r requirements.txt)")
        

if __name__ == "__main__":
    main()
    # C406 , Rahul Wilson

