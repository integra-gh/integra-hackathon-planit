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

BUCKET_NAME = os.getenv("BUCKET_NAME")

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

@tool
def map_generator(prompt: str) -> dict:
    """
    Process and generate code and execute the code to generate the base map based on the user query

    Args:
        prompt: A user query about the location, the requirements needed for urban planning

    Returns:
        A dictionary or json response that consists of the generated code, the base map image S3 url and the user prompt given by the user initially
    """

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
        NEVER use ox.config AT ALL as it is deprecated.

        Add this in the beginning fo your code:
        import matplotlib
        matplotlib.use('Agg')

        Output:
        - The code to execute to display the final image (make sure the executable code would generate a png image)

        """

    try:

        map_gen_agent = Agent(model=bedrock_model, system_prompt=system_prompt,  tools=[python_repl])

        response = map_gen_agent.structured_output(output_model=CodeGen, prompt=prompt)

        generated_code = response.code
        print("Generated the following code:\n")
        print(generated_code)

        result = map_gen_agent.tool.python_repl(code=generated_code, interactive=False)

        print("Execution complete.\n")
        print(result)

        png_files = sorted(glob.glob("*.png"), key=os.path.getmtime, reverse=True)
        latest_png = png_files[0] if png_files else None

        if latest_png:
            print(f"\nMap image generated: {latest_png}")
        else:
            print("\n⚠️ No PNG image found after code execution.")
            latest_png = None

        s3 = session.client('s3')
        bucket_name = BUCKET_NAME
        object_key = f"initial_maps/{latest_png}"
        s3.upload_file(latest_png, bucket_name, object_key)

        image_s3_url = s3.generate_presigned_url(
            'get_object',
            Params={'Bucket': bucket_name, 'Key': object_key},
            ExpiresIn=86400  
        )

        print("Generated presigned URL:", image_s3_url)

        final_response = {
            "user_prompt": prompt,
            "generated_code": generated_code,
            "map_image_path": image_s3_url
        }

        final_response = json.dumps(final_response, indent=4)
        
        return final_response 

    except Exception as e:
        return f"Error in research assistant: {str(e)}"

# res = map_generator("Design an eco-friendly suburban district 3 km wide near Liwa, Abu dhabi — with villa clusters, two schools, three parks, and a water treatment plant, avoiding steep terrain and roads.")

# print(res)