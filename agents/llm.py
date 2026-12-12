from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen3:4b-instruct",
    temperature=0.1,              # low randomness
    num_ctx=4096,                 # context window
    keep_alive="30m"
)