from strands import Agent
import boto3
from bedrock_agentcore.memory import MemoryClient
from strands_tools.agent_core_memory import AgentCoreMemoryToolProvider
from agents.base_map_gen import map_generator
from agents.map_interpreter import interpret_map_output
from agents.final_map_gen import final_map_output

MAIN_SYSTEM_PROMPT = """
You are an assistant that follows the exact flow based on the query given to the agents:
1. To generate a base map -> Use map_generator tool
2. To get the relevant features based on the generated map -> Use interpret_map_output tool
3. To generate the final map output required for urban planning -> Use final_map_output tool

Always follow this workflow through out from 1-3
"""

def urban_planning_agent(query: str):

    orchestrator = Agent(
        system_prompt=MAIN_SYSTEM_PROMPT,
        callback_handler=None,
        tools=[map_generator, interpret_map_output, final_map_output]
    )

    # customer_query = "Design an eco-friendly suburban district 3 km wide near Liwa, Abu dhabi — with villa clusters, two schools, three parks, and a water treatment plant, avoiding steep terrain and roads."

    response = orchestrator(query)
    
    return response

# print(response)