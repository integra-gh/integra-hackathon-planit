from strands import Agent, tool
from strands_tools import python_repl
from strands.models import BedrockModel
import boto3
from pydantic import BaseModel, Field
from typing import Optional, List
import os
import glob
import json
from dotenv import load_dotenv
load_dotenv()

os.environ["BYPASS_TOOL_CONSENT"] = "true"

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

BUCKET_NAME = os.getenv("BUCKET_NAME")

class UrbanPlan(BaseModel):
    code: str

@tool
def final_map_output(urban_planner_input: dict, map_output: dict):
    """
    Process and analyse the dictonary received from the previous agent to give out the final image with all the features and components needed for urban planning

    Args:
        urban_planner_input: The dictionary or json that consists of the the location, radius of the region in the map, along with the existing and required features and some possible constraints based on the evaluation.
        map_output: The dictionary or json that consists of the generated code, user input and the image url of the base map.

    Returns:
        A dictionary or json response that consists of the final s3 image url that has the final output image with regards the user query on urban planning in the region.
    """

    map_gen_system_prompt = """
        You are the Urban Planner Agent. Your task is to analyze a given base map from the location given by the user and produce Python code that simulates an *urban planning overlay*.

        You will receive:
        - A JSON object describing existing map features, context, and infrastructure.
        - The generated code that gives out the base map of the area where the urban planning is required by the user's query
        - The URL of the base map image.

        Your goal:
        1. Understand what features exist already (roads, terrain, etc.).
        2. Generate spatially plausible zones for the missing features (from `needed_features`). (You don't have to attach everything mentioned directly, only put the PLAUSIBLE ones)
        3. Produce executable Python code that:
        - Uses the given base map image
        - Adds overlay layers using geopandas, shapely, matplotlib, or folium
        - Places markers or polygons for the different amenities mentioned by the user query
        - Outputs a high-resolution html file for example in `<filename>.html`
        4. Note that:
        - The existing layers need not be implemented in the map.
        - Only the required layers needs to be implemented based on what existing layers are available already.
        - No need to mention about pedestrian paths or cycling lanes in the map. Mention the other parts.

        Use these libraries as needed:
        - osmnx, geopandas, shapely, matplotlib, folium, rasterio, networkx
        - Interactive display so output in html format

        Your code must:
        - Be fully executable standalone code
        - Save the final map as `<filename>.html`

        """

    
    urban_agent = Agent(
        model=bedrock_model,
        system_prompt=map_gen_system_prompt,
        tools=[python_repl]
    )

    prompt = f"""
    Use this context:
    {urban_planner_input}

    {map_output}
    """

    response = urban_agent.structured_output(
        output_model=UrbanPlan,
        prompt=prompt
    )

    print("\nMap interpretation complete:\n")
    print(response)

    gen_code = response.code

    result = urban_agent.tool.python_repl(code=gen_code, interactive=False)

    print("Execution complete.\n")
    print(result)

    html_files = sorted(glob.glob("*.html"), key=os.path.getmtime, reverse=True)
    latest_html = html_files[0] if html_files else None

    if latest_html:
        print(f"\nMap image generated: {latest_html}")
    else:
        print("\n⚠️ No HTML file found after code execution.")
        latest_html = None

    s3 = session.client('s3')
    bucket_name = BUCKET_NAME
    object_key = f"final_maps/{latest_html}"
    s3.upload_file(latest_html, bucket_name, object_key)

    image_s3_url = s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': bucket_name, 'Key': object_key},
        ExpiresIn=86400  
    )

    print("Generated presigned URL:", image_s3_url)

    final_response = {
        "final_image": image_s3_url
    }

    return json.dumps(final_response, indent=4)

# res = final_map_output(final_output)

# print(res)