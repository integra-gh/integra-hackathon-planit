import logging

from bedrock_agentcore.memory import MemoryClient
from strands import Agent
from strands.models import BedrockModel

from utils.ac_mem import (
    MemoryHookProvider,
    create_ac_memory,
    view_stored_memory,
)
from agents.base_map_gen import map_generator
from agents.final_map_gen import final_map_output
from agents.map_interpreter import interpret_map_output
import boto3 

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

client = MemoryClient(region_name="us-east-1")
memory_name = "UrbanPlannerAgentMemory"

session_bedrock = boto3.Session(
    region_name='us-east-1',
    profile_name="dev-cloud"
)

memory_id = create_ac_memory(memory_name=memory_name, client=client)

MAIN_SYSTEM_PROMPT = """
You are an assistant that follows the exact flow based on the query given to the agents:
1. To generate a base map -> Use map_generator tool
2. To get the relevant features based on the generated map -> Use interpret_map_output tool
3. To generate the final map output required for urban planning -> Use final_map_output tool

IMPORTANT NOTE: DO NOT MENTION OR GIVE THE LINK TO VIEW THE PLAN IN YOUR FINAL RESPONSE. JUST GIVE ONLY A BRIEF DESCRIPTION ABOUT THE FINAL MAP OUTPUT.

DO NOT RESPOND TO QUERIES WHICH ARE NOT EITHER GREETINGS OR RELATED TO URBAN PLANNING.

Always follow this workflow through out from 1-3
"""

# Create a Bedrock model with guardrail configuration
bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    guardrail_id="7wqcehj05f82",  # Your Bedrock guardrail ID
    guardrail_version="1",  # Guardrail version
    guardrail_trace="enabled",
    boto_session=session_bedrock
)

hooks = MemoryHookProvider(client, memory_id)

def urban_planning_agent(query: str, session_id: str):
    actor_id = "urban_planner_actor"

    orchestrator = Agent(
        system_prompt=MAIN_SYSTEM_PROMPT,
        callback_handler=None,
        tools=[map_generator, interpret_map_output, final_map_output],
        hooks=[hooks],
        state={"actor_id": actor_id, "session_id": session_id},
        model=bedrock_model,
    )

    logger.info(view_stored_memory(client, memory_id, actor_id, session_id))
    logger.info(f"Session ID - aws_pricing: {session_id}")

    # customer_query = "Design an eco-friendly suburban district 3 km wide near Liwa, Abu dhabi — with villa clusters, two schools, three parks, and a water treatment plant, avoiding steep terrain and roads."

    response = orchestrator(query)

    # Handle potential guardrail interventions
    if response.stop_reason == "guardrail_intervened":
        print("Content was blocked by guardrails, conversation context overwritten!")

    return response


# print(response)
