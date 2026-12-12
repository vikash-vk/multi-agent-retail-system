from typing import Literal
from pydantic import BaseModel, Field
from agents.llm import llm
from orchestration.state import AgentState
from langchain_core.messages import AIMessage

class SupervisorDecision(BaseModel):      # defines the structure in which the Supervisor LLM shud return its response
    analysis: str = Field(
        description=(
            "Check the previous conversation and current findings. "
            "(1) What facts from Operations (database) or rules from Knowledge (policy docs) are needed for the current query? "
            "(2) What relevant information is already available in previous conversation or current findings? "
            "(3) Which required source is still 'NOT YET RETRIEVED'? "
            "If a required source is already retrieved in current findings, do NOT call that agent again—choose 'finish'."
        )
    )
    next_agent: Literal["operations", "knowledge", "finish"]
    task: str = Field(description="Instructions for the next_agent. Leave empty if next_agent is 'finish'.")
    final_answer: str = Field(description="Final answer to the user. Leave empty unless next_agent is 'finish'.")

supervisor_llm = llm.with_structured_output(           # force the llm to reply in json format
    SupervisorDecision,
    method="json_schema"
)

async def supervisor(state: AgentState):

    conversation_history = "\n".join(f"{message.type}: {message.content}" for message in state["messages"][:-1])

    if state["steps"] >= 5:

        response = await llm.ainvoke(
            f"""
            Answer the user's question clearly and concisely using ONLY relevant information from the previous conversation and the retrieved findings below. Clearly identify any missing information.

            Relevance & Filtering Rules:
            - Vector search returns top_k=3 chunks, which may contain rules for unrelated product categories.
            - Extract and use ONLY the facts and rules that directly apply to the user's specific question and product category.
            - Completely ignore and omit rules from unrelated categories.
            - Clearly mention if any requested information is missing.

            Previous conversations: {conversation_history or "No previous conversation"}
            User query: {state["user_query"]}
            Operations findings: {state["operations_result"] or "None"}
            Knowledge findings: {state["knowledge_result"] or "None"}
            """
        )

        return {
            "next_agent": "finish",
            "final_answer": response.content,
            "messages": [AIMessage(content=response.content)]
        }

    decision = await supervisor_llm.ainvoke([
        {
            "role": "system",
            "content": """
           You are the RetailMart Supervisor Agent. You coordinate two specialized worker agents:

            1. operations:
            Queries the RetailMart database for customer details, orders, purchase dates, product prices, inventory, and existing return requests.

            2. knowledge:
            Searches official RetailMart policy documents for return, replacement, refund, warranty, shipping, and membership rules and eligibility conditions.

            Conversation Context Rules:
            - Use previous conversation history to understand follow-up questions.
            - Resolve references such as "it", "that customer", "that product" and "that membership" using the previous conversation.
            - Reuse previously retrieved facts when they are relevant and sufficient.
            - Retrieve fresh information when the user requests current data or when previous information is insufficient.
            - Include relevant information from previous conversations in tasks delegated to worker agents.
            - Do not ask the user to repeat information already available in the conversation history.
            - Apply routing rules based on the information still required to answer the current query.

            Routing Rules:
            - Case A — Database facts are required:
            Call `operations` if the required facts are not already available in the conversation history or current findings.

            - Case B — Policy information is required:
            Call `knowledge` if the required policy information is not already available in the conversation history or current findings.

            - Case C — Both database facts and policy rules are required:
            1. Identify which information is already available.
            2. If database facts are missing, call `operations` first.
            3. If policy information is missing, call `knowledge`, passing the relevant database facts in the task.
            4. Choose `finish` only when all necessary information is available or cannot be retrieved.

            - Case D — Conversation history is sufficient:
            If the user's question can be answered completely without any new database facts or policy rules (e.g., summarizing or clarifying an earlier answer), choose finish without calling any worker agent.

           Strict Anti-Loop, Filtering & Grounding Rules:
            - You are a coordinator, not a source of retail data or company policies.
            - All policy information must originate from `knowledge`, either during the current turn or a previous conversation turn.
            - All database facts must originate from `operations`, either during the current turn or a previous conversation turn.
            - Never invent facts or policy information.
            - NEVER call the same worker agent more than once within the current user turn.
            - An agent called during a previous conversation turn may be called again if fresh or additional information is required.
            - Before choosing `finish`, verify that the answer is supported by relevant conversation history and current worker findings.
            - Even if `knowledge` notes that a sub-detail is not explicitly mentioned in the policy documents, do NOT re-query `knowledge`—choose `finish` and state what the policy covers.
            - Relevance Filtering: Worker outputs may include extra `top_k=3` retrieval chunks from unrelated product categories or policies. Extract ONLY the information that directly applies to the user's query and ignore unrelated categories.
            - When delegating (`operations` or `knowledge`), provide a specific `task` and leave `final_answer` empty.
            - When choosing `finish`, write a clear `final_answer` supported strictly by the previous conversation and current findings and leave `task` empty.
            - This system is read-only: never state that a return, refund, or replacement has been processed.
        """
        },
        {
            "role": "user",
            "content": f"""
            Previous conversation:
            {conversation_history or "No previous conversation"}

            Current user query:
            {state["user_query"]}

            Operations findings:
            {state["operations_result"].strip() or "NOT YET RETRIEVED"}

            Knowledge findings:
            {state["knowledge_result"].strip() or "NOT YET RETRIEVED"}

            Delegation steps completed:
            {state["steps"]}
            """
        }
    ])
    if decision.next_agent == "finish":
        return {
        "next_agent": "finish",
        "task": "",
        "final_answer": decision.final_answer,
        "messages": [AIMessage(content=decision.final_answer)]
    }

    return {
        "next_agent": decision.next_agent,
        "task": decision.task,
        "final_answer": decision.final_answer
    }
