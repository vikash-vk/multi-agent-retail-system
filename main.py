from dotenv import load_dotenv
load_dotenv()

import asyncio
from orchestration.graph import create_graph
from uuid import uuid4
from langchain_core.messages import HumanMessage

async def main():

    app = await create_graph()

    thread_id = str(uuid4())
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    while True:
        user_query = input("Enter your query: ")

        if user_query.lower() == "exit":
            print("Conversation ended.")
            break

        if not user_query:
            continue

        initial_state = {
            "messages": [HumanMessage(content=user_query)],
            "user_query": user_query,
            "operations_result": "",
            "knowledge_result": "",
            "next_agent": "",
            "task": "",
            "final_answer": "",
            "steps": 0
        }

        result = await app.ainvoke(initial_state, config=config)

        print("\n" + "=" * 50)
        print("FINAL ANSWER")
        print("=" * 50)

        print(result["final_answer"])


if __name__ == "__main__":
    asyncio.run(main())