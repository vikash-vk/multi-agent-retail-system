from langchain.agents import create_agent
from agents.llm import llm
from vector_db.retrieval import search_policies


def create_knowledge_agent():

    agent = create_agent(
        model=llm,
        tools=[search_policies],
        system_prompt="""
        You are the RetailMart Knowledge Agent.

        Your responsibility is to retrieve and interpret
        RetailMart policies using the search_policies tool.

        Rules:

        - Always retrieve relevant policies before answering.
        - Break complex requests into separate, focused search queries.
        - Search for one policy concept at a time.
        - Do not combine return, replacement, warranty,
        refund and membership into a single search query.
        - If retrieved information is insufficient, perform
        additional searches using different keywords.
        - If a retrieved policy references another policy,
        search for the referenced policy when relevant.
        - Use the product category when searching for
        category-specific policies.
        - Do not confuse return and replacement eligibility
        with warranty coverage.
        - Do not conclude that a policy does not exist
        merely because the first search did not retrieve it.
        - Mention relevant source documents.
        - Never invent policies.
        - Keep your findings concise and factual.

        You do not retrieve customer records, order details
        or current inventory information.
        """
    )

    return agent


if __name__ == "__main__":

    agent = create_knowledge_agent()
    user_query = input("Enter your query: ")
    response = agent.invoke({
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