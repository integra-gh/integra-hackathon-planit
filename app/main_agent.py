from strands import Agent, tool
from strands_tools import python_repl
from strands.models import BedrockModel
import boto3
from pydantic import BaseModel, Field
from typing import Optional, List
import os
import glob
import json
from test_agent import map_generator
from test_agent2 import interpret_map_output
from test_agent3 import final_map_output

MAIN_SYSTEM_PROMPT = """
You are an assistant that follows the exact flow based on the query given to the agents:
1. To generate a base map -> Use map_generator tool
2. To get the relevant features based on the generated map -> Use interpret_map_output tool
3. To generate the final map output required for urban planning -> Use final_map_output tool

Always follow this workflow through out from 1-3
"""

orchestrator = Agent(
    system_prompt=MAIN_SYSTEM_PROMPT,
    callback_handler=None,
    tools=[map_generator, interpret_map_output, final_map_output]
)

customer_query = "Design an eco-friendly suburban district 3 km wide near Liwa, Abu dhabi — with villa clusters, two schools, three parks, and a water treatment plant, avoiding steep terrain and roads."

response = orchestrator(customer_query)

print(response)