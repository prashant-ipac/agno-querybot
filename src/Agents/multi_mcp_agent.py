import asyncio
from os import getenv
from dotenv import load_dotenv
from agno.agent import Agent
from agno.tools.mcp import MultiMCPTools
import os
from src.utils.llm_model import *
from constants import *
from src.utils.helper import *
from agno.utils.log import logger
# from src.utils.helper import get_or_create_user, get_or_create_session

SESSION_ID = ""
USER_ID = ""

async def run_agent(message: str, userID: str, sessionID: str) -> None:
    # Initialize the MCP tools
    global SESSION_ID, USER_ID

    if not SESSION_ID:
        session_id = get_or_create_session(userID, sessionID)
        SESSION_ID = session_id

    if not USER_ID:
        user_id = get_or_create_user(userID)
        USER_ID = user_id
    
    

    print(f"Using UserID {USER_ID} and sessionID {SESSION_ID}")

    mcp_tools = MultiMCPTools(
        [
            "uvx chroma-mcp --client-type persistent --data-dir '/home/prashant/Querybot/data/manifesto_vectordb' --database manifesto-rag-chroma",
            "uvx postgres-mcp 'postgresql://postgres:1234@localhost:5432/ipacelections'",
        ],
        timeout_seconds=30,
    )

    # Connect to the MCP servers
    try:
        async with mcp_tools as mcp_tool:
            # print(mcp_tool)
            agent = Agent(
                session_id=SESSION_ID,
                user_id=USER_ID,
                model=get_model(MODEL_ID,MODEL_API_KEY),
                tools=[mcp_tool],
                instructions=GLOBAL_INSTRUCTIONS,
                markdown=True,
                show_tool_calls=True,
                # memory = memory,
                # enable_agentic_memory = True,
                # enable_user_memories = True,
                # storage = storage,
                add_history_to_messages=True,
                read_chat_history=True,
                num_history_runs=3,
            )
            response = await agent.arun(message)
            # user_memories = memory.get_session_summary(user_id=USER_ID, session_id=SESSION_ID)
            # for m in user_memories:
            #     print(f"Memory: {m.memory}")
            #     print(f"Topics: {m.topics}")
            #     print(f"Last Updated: {m.last_updated}")

            await agent.aprint_response(message, user_id=USER_ID,session_id=SESSION_ID,stream=True,stream_intermediate_steps=True)
            return response
    except Exception as e:
        raise RuntimeError(f"Error connecting to MCP server or running agent: {e}") from e

async def main():
    """
    Example usage of the agent.
    """

    while True:
        try:
            # Run the agent with a sample query
            user_input = input("ASK: ")
            response = await run_agent(user_input)
            logger.info(f"Agent Response: {response.content}")
        except ValueError as ve:
            logger.error(f"Configuration error: {ve}")
        except RuntimeError as re:
            logger.error(f"Runtime error: {re}")    
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    asyncio.run(main())