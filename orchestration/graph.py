from langgraph.graph import StateGraph, START, END
from orchestration.state import AgentState
from agents.supervisor_agent import supervisor
from agents.operations_agent import create_operations_agent
from agents.knowledge_agent import create_knowledge_agent
from langgraph.checkpoint.memory import InMemorySaver

async def create_graph():

    operations_agent = await create_operations_agent()
    knowledge_agent = create_knowledge_agent()

    async def operations_node(state: AgentState):          # node for operations agent

        print("\n[Supervisor -> Operations Agent]")
        print("Task:", state["task"])

        response = await operations_agent.ainvoke({
            "messages": [
                {
                    "role": "user",
                    "content": state["task"]
                }
            ]
        })

        result = response["messages"][-1].content

        for message in response["messages"]:
            if message.type == "ai" and message.tool_calls:
                for tool_call in message.tool_calls:
                    print("MCP Tool Called:", tool_call["name"])
            elif message.type == "tool":
                print("Tool Result:", message.content)

        print("Operations Result:", result)

        return {
            "operations_result":
                state["operations_result"] + "\n" + result,

            "steps": state["steps"] + 1
        }


    async def knowledge_node(state: AgentState):           # node for knowledge agent

        print("\n[Supervisor -> Knowledge Agent]")
        print("Task:", state["task"])

        response = await knowledge_agent.ainvoke({
            "messages": [
                {
                    "role": "user",
                    "content": state["task"]
                }
            ]
        })

        result = response["messages"][-1].content

        for message in response["messages"]:
            if message.type == "ai" and message.tool_calls:
                for tool_call in message.tool_calls:
                    print("Tool Called:", tool_call["name"])
            elif message.type == "tool":
                print("Tool Result:", message.content)

        print("Knowledge Result:", result)

        return {
            "knowledge_result":
                state["knowledge_result"] + "\n" + result,

            "steps": state["steps"] + 1
        }


    def route(state: AgentState):            # reads the value of next_agent from the current state and returns it.
        return state["next_agent"]


    graph = StateGraph(AgentState)                # a graph is initialized

    graph.add_node("supervisor", supervisor)
    graph.add_node("operations", operations_node)
    graph.add_node("knowledge", knowledge_node)

    graph.add_edge(START, "supervisor")          # every user query begins at the supervisor 

    graph.add_conditional_edges(
        "supervisor",                         
        route,
        {
            "operations": "operations",
            "knowledge": "knowledge",
            "finish": END
        }
    )

    graph.add_edge("operations", "supervisor")
    graph.add_edge("knowledge", "supervisor")

    memory = InMemorySaver()
    return graph.compile(checkpointer=memory)