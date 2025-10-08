from strands import Agent
from strands_tools import python_repl
from strands.models import BedrockModel
import boto3
from pydantic import BaseModel, Field
from typing import Optional, List
import os

os.environ["BYPASS_TOOL_CONSENT"] = "true"

class CodeGen(BaseModel):
    code: str

session = boto3.Session(
    region_name='us-east-1',
    profile_name='dev-cloud' 
)

bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    boto_session=session
)

system_prompt = """
You are the Map Generator Agent, responsible for fetching and rendering a base map image of a user-specified location and radius.
Your job is to identify the location that would help you get the coordinates of the location in turn fetch OpenStreetMap or satellite tiles for that area, and produce a PNG image showing the target region.

In order to complete this process you only have to GENERATE the code for this

Use these Python libraries internally:
- geopy → geocode the location name to (latitude, longitude).
- osmnx → retrieve OpenStreetMap geometry (roads, water, landuse).
- contextily or folium → render a base map or street-level view.

Important:
Center the map at the geocoded coordinates and cover the radius (in km) provided by the user.
If the user omits a radius, default to 3 km.
Produce a static map (PNG) suitable for AI-based or human visualization.
Do not add analysis layers, zoning, or annotations — only a clean, high-resolution base map.

Code notes:
You are using a osmnx library that has >2.0 so you should call 'features_from_point' function not 'geometries_from_point' function

Add this in the beginning fo your code:
import matplotlib
matplotlib.use('Agg')

Output:
- The code to execute to display the final image (make sure the executable code would generate a png image)

"""

map_gen_agent = Agent(model=bedrock_model, system_prompt=system_prompt,  tools=[python_repl])

response = map_gen_agent.structured_output(output_model=CodeGen, prompt="Design an eco-friendly suburban district 3 km wide near Liwa, Abudhabi — with villa clusters, two schools, three parks, and a water treatment plant, avoiding steep terrain and roads.")

generated_code = response.code
print("Claude generated the following code:\n")
print(generated_code)

result = map_gen_agent.tool.python_repl(code=generated_code, interactive=False)

print("Execution complete.\n")
print(result)