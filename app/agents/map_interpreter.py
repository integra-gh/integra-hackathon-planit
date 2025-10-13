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
    region_name='us-east-1',
    profile_name='dev-cloud' 
)

bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    boto_session=session
)

# output = {
#     "user_prompt": "Design an eco-friendly suburban district 3 km wide near Al Qua'a, Abu dhabi \u2014 with villa clusters, two schools, three parks, and a water treatment plant, avoiding steep terrain and roads.",
#     "generated_code": "import matplotlib\nmatplotlib.use('Agg')\n\nimport matplotlib.pyplot as plt\nimport osmnx as ox\nimport contextily as ctx\nfrom geopy.geocoders import Nominatim\nimport geopandas as gpd\nfrom shapely.geometry import Point\nimport numpy as np\n\n# Geocode the location\ngeolocator = Nominatim(user_agent=\"map_generator\")\nlocation = geolocator.geocode(\"Al Qua'a, Abu Dhabi, UAE\")\n\nif location is None:\n    # Fallback coordinates for Al Qua'a area in Abu Dhabi\n    lat, lon = 24.4539, 54.3773\n    print(\"Using fallback coordinates for Al Qua'a area\")\nelse:\n    lat, lon = location.latitude, location.longitude\n    print(f\"Found coordinates: {lat}, {lon}\")\n\n# Set radius in meters (3 km)\nradius = 3000\n\n# Create a figure with high resolution\nfig, ax = plt.subplots(figsize=(15, 15), dpi=300)\n\ntry:\n    # Get road network\n    G = ox.graph_from_point((lat, lon), dist=radius, network_type='all')\n    \n    # Convert to GeoDataFrame for plotting\n    nodes, edges = ox.graph_to_gdfs(G)\n    \n    # Plot the road network\n    edges.plot(ax=ax, linewidth=0.8, color='gray', alpha=0.7)\n    \n    # Get additional features like buildings, landuse, water bodies\n    try:\n        # Get buildings\n        buildings = ox.features_from_point((lat, lon), dist=radius, tags={'building': True})\n        if not buildings.empty:\n            buildings.plot(ax=ax, color='lightgray', alpha=0.6, edgecolor='white', linewidth=0.1)\n    except:\n        print(\"No buildings found or error retrieving buildings\")\n    \n    try:\n        # Get water features\n        water = ox.features_from_point((lat, lon), dist=radius, tags={'natural': 'water'})\n        if not water.empty:\n            water.plot(ax=ax, color='lightblue', alpha=0.7)\n    except:\n        print(\"No water features found or error retrieving water features\")\n    \n    try:\n        # Get landuse features\n        landuse = ox.features_from_point((lat, lon), dist=radius, tags={'landuse': True})\n        if not landuse.empty:\n            # Plot different landuse types with different colors\n            residential = landuse[landuse['landuse'].isin(['residential'])]\n            if not residential.empty:\n                residential.plot(ax=ax, color='lightyellow', alpha=0.3)\n            \n            commercial = landuse[landuse['landuse'].isin(['commercial', 'retail'])]\n            if not commercial.empty:\n                commercial.plot(ax=ax, color='lightcoral', alpha=0.3)\n            \n            industrial = landuse[landuse['landuse'].isin(['industrial'])]\n            if not industrial.empty:\n                industrial.plot(ax=ax, color='lightgray', alpha=0.3)\n                \n            green = landuse[landuse['landuse'].isin(['grass', 'forest', 'park', 'recreation_ground'])]\n            if not green.empty:\n                green.plot(ax=ax, color='lightgreen', alpha=0.4)\n    except:\n        print(\"No landuse features found or error retrieving landuse features\")\n\nexcept Exception as e:\n    print(f\"Error retrieving OSM data: {e}\")\n    print(\"Creating basic map with satellite imagery\")\n\n# Create a circle to show the target area boundary\ncircle = Point(lon, lat).buffer(radius/111000)  # Approximate conversion to degrees\ncircle_gdf = gpd.GeoDataFrame([1], geometry=[circle], crs='EPSG:4326')\n\n# Plot the boundary circle\ncircle_gdf.boundary.plot(ax=ax, color='red', linewidth=2, alpha=0.8)\n\n# Add center point\nax.plot(lon, lat, 'ro', markersize=8, label='Al Qua\\'a Center')\n\n# Set map bounds\nbuffer_deg = radius / 111000 * 1.1  # Add 10% buffer\nax.set_xlim(lon - buffer_deg, lon + buffer_deg)\nax.set_ylim(lat - buffer_deg, lat + buffer_deg)\n\n# Add basemap (satellite imagery)\ntry:\n    # Convert to Web Mercator for contextily\n    bounds = ax.get_xlim() + ax.get_ylim()\n    ctx.add_basemap(ax, crs='EPSG:4326', source=ctx.providers.Esri.WorldImagery, alpha=0.3)\nexcept Exception as e:\n    print(f\"Could not add satellite basemap: {e}\")\n\n# Styling\nax.set_aspect('equal')\nax.set_title(f'Al Qua\\'a, Abu Dhabi - Base Map\\n3km Radius for Eco-Friendly Suburban District Planning', \n             fontsize=16, fontweight='bold', pad=20)\nax.set_xlabel('Longitude', fontsize=12)\nax.set_ylabel('Latitude', fontsize=12)\n\n# Add grid\nax.grid(True, alpha=0.3)\n\n# Add legend\nax.legend(loc='upper right')\n\n# Add scale and north arrow\n# Simple scale bar (approximate)\nscale_lon = lon - buffer_deg * 0.8\nscale_lat = lat - buffer_deg * 0.8\nscale_length = 0.01  # roughly 1km at this latitude\nax.plot([scale_lon, scale_lon + scale_length], [scale_lat, scale_lat], 'k-', linewidth=3)\nax.text(scale_lon + scale_length/2, scale_lat - buffer_deg*0.05, '~1km', \n        ha='center', fontsize=10, fontweight='bold')\n\n# North arrow\narrow_lon = lon + buffer_deg * 0.8\narrow_lat = lat + buffer_deg * 0.7\nax.annotate('N', xy=(arrow_lon, arrow_lat), xytext=(arrow_lon, arrow_lat + buffer_deg*0.1),\n            arrowprops=dict(arrowstyle='->', lw=2, color='black'),\n            fontsize=14, fontweight='bold', ha='center')\n\nplt.tight_layout()\n\n# Save the map\nplt.savefig('al_quaa_base_map.png', dpi=300, bbox_inches='tight', \n            facecolor='white', edgecolor='none')\nplt.show()\n\nprint(\"Base map generated successfully: al_quaa_base_map.png\")\nprint(f\"Map center: {lat:.4f}\u00b0N, {lon:.4f}\u00b0E\")\nprint(f\"Coverage area: {radius/1000} km radius\")\nprint(\"This base map is ready for eco-friendly suburban district planning with:\")\nprint(\"- Villa clusters\")\nprint(\"- Two schools\")\nprint(\"- Three parks\") \nprint(\"- Water treatment plant\")\nprint(\"- Consideration for terrain and existing roads\")",
#     "map_image_path": "https://hackathon-planit.s3.amazonaws.com/initial_maps/al_quaa_base_map.png?AWSAccessKeyId=ASIA2K4GQ63S5NDP4DF5&Signature=0lrP5n9RP2%2F7gVNITGU5qMCQkVM%3D&x-amz-security-token=FwoGZXIvYXdzEE0aDLPREjf4f%2B06Y2myOCK%2FAUS4KKKT1fDJTkD77FbWdFh44Cokgp0clv5moKnAF17Vq0GIOf9PHzIFM816%2FLhTSQ8OS7pEibVhaxOugvMkTwuW2aHQwqQOU83xrK9%2BToMSMZ7mNEgWHUImlYSMADl%2BFvypwCmXsoXh0nyWfFiSP9jCGz9peCXlYxL0mVSZQoyDUB5%2FlYHYmY%2Fohl8v8icyd%2FpAfrCxODn8xnlwFHdBNdBE6Noz%2FuccqP5%2BZ5CdD%2BsoaDGEAhBXZkDXHOT6OtlsKOC0nscGMi3l4AxZ4lHAd9v5lSqt2hk0IWuwKb6hA71aH8iPMeRhob4v4%2Fz7ARAelNx5YjA%3D&Expires=1760095285"
# }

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