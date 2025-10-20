from strands import Agent, tool
from strands_tools import python_repl
from strands.models import BedrockModel
import boto3
from pydantic import BaseModel, Field
from typing import Optional, List
import os
import glob
import json

os.environ["BYPASS_TOOL_CONSENT"] = "true"

class CodeGen(BaseModel):
    code: str

session = boto3.Session(
    region_name='me-central-1'
)

session_bedrock = boto3.Session(
    region_name='us-east-1'
)

bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    boto_session=session_bedrock
)

class MapContext(BaseModel):
     context_output: dict

@tool
def interpret_map_output(map_output: dict):
    """
    Process and analyse the dictonary received from the previous agent to give out a interpretation on the existing features, required features etc.

    Args:
        map_output: The dictionary or json that consists of the generated code, user input and the image url of the base map.

    Returns:
        A dictionary or json response that consists of the location, radius of the region in the map, along with the existing and required features and some possible constraints based on the evaluation.
    """

    interpreter_system_prompt = """
    You are the Map Interpreter Agent.

    Your task is to analyze a previously generated base map and the Python code that created it.
    From these, infer what environmental or urban features the map currently includes and
    determine the contextual attributes relevant to urban planning.

    Inputs you will receive:
    - The user's original planning prompt.
    - The Python code used to generate the map.
    - The path to the generated map image.

    You must:
    1. Parse the code logically to understand what geographic layers were fetched or plotted
    (e.g. roads, water bodies, landuse, buildings, parks, residential zones).
    2. Summarize what the current map likely contains, given the imported libraries and tags used.
    3. Infer what elements are still missing or need to be designed (e.g. villa clusters, schools, parks, roads etc.).
    4. If possible add like road infrastructure as well in an as realistic way as possible.
    5. Produce a structured JSON response describing (only the ones mentioned below should be given as output):
        - location : The location given by the user
        - radius_km : The Radius of the region marked
        - existing_layers: The existing features present on the map
        - required_layers: The required features to be implemented based on the requirement
        - constraints: Any complications or constraints based on the information observed or given

        for example:
        {
        "location": "Al Haffar, Abu Dhabi",
        "radius_km": 3,
        "existing_layers": ["roads", "buildings", "parks"],
        "required_layers": ["villa_clusters", "schools", "parks", "treatment_plant"],
        "constraints": {
            "avoid_steep_terrain": 'true',
            "use_existing_roads": 'true',
            "add_roads": 'true'
        }
        }
    """
    
    interpreter_agent = Agent(
        model=bedrock_model,
        system_prompt=interpreter_system_prompt
    )

    prompt = f"""
        The user asked: {map_output['user_prompt']}

        Here is the code used to generate the map:
        {map_output['generated_code']}

        perl
        Copy code

        The map image is saved at: {map_output['map_image_path']}

        Interpret what this map represents and what urban planning
        features still need to be designed.
    """

    response = interpreter_agent.structured_output(
        output_model=MapContext,
        prompt=prompt
    )

    print("\nMap interpretation complete:\n")
    print(response)

    final_response = response.context_output

    final_response = json.dumps(final_response, indent=4)

    return final_response

# res = interpret_map_output(output)

# print(res)