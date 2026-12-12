import asyncio
import sys

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from agents.llm import llm


async def create_operations_agent():

    client = MultiServerMCPClient({                     # mcp client         
        "retail": {
            "command": sys.executable,
            "args": ["-m", "mcp_server.server"],
            "transport": "stdio"
        }
    })

    tools = await client.get_tools()                    # connects to mcp server and discovers the availabe tools

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="""
        You are the RetailMart Operations Agent.

        Your responsibility is to retrieve factual information
        using the available MCP tools.

        Rules:

        - Always use tools to obtain retail data.
        - Use get_order_details for order information.
        - Use get_product_details for current product price,
        stock availability and warranty duration.
        - Use get_return_status to verify existing return requests.
        - Use get_customer_details for customer information.
        - Use get_customer_orders for purchase history.
        - Use search_products to find products by name or category.

        - If a task requires multiple types of information,
        call all necessary tools.
        - Never assume information that was not returned by a tool.
        - If a particular detail has not been verified,
        explicitly state that it has not been verified.
        - Preserve important IDs, dates, prices and quantities.
        - Keep responses concise and factual.

        You do not determine retail policy eligibility.
        """
    )

    return agent


if __name__ == "__main__":

    async def main():

        agent = await create_operations_agent()
        user_query = input("Enter your query: ")
        response = await agent.ainvoke({
            "messages": [
                {
                    "role": "user",
                    "content": user_query
                }
            ]
        })
        for message in response["messages"]:
            if message.type == "ai" and message.tool_calls:
                for tool_call in message.tool_calls:
                    print("\nTool Called:", tool_call["name"])

        print("\nFinal Answer:")
        print(response["messages"][-1].content)

    asyncio.run(main())