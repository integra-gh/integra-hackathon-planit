from strands import Agent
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
    3. Infer what elements are still missing or need to be designed (e.g. villa clusters, schools, parks).
    4. Produce a structured JSON response describing:
    - `existing_features`: list of inferred features already shown
    - `needed_features`: list of features still to plan or add
    - `recommended_tools`: which libraries or APIs could handle those additions
    - `context_summary`: concise reasoning about the geography or constraints

    """
output = {
    "user_prompt": "Design an eco-friendly suburban district 3 km wide near Liwa, Abudhabi \u2014 with villa clusters, two schools, three parks, and a water treatment plant, avoiding steep terrain and roads.",
    "generated_code": "import matplotlib\nmatplotlib.use('Agg')\n\nimport matplotlib.pyplot as plt\nimport osmnx as ox\nimport contextily as ctx\nfrom geopy.geocoders import Nominatim\nimport numpy as np\nimport warnings\nwarnings.filterwarnings('ignore')\n\n# Geocode Liwa, Abu Dhabi to get coordinates\ngeolocator = Nominatim(user_agent=\"map_generator\")\nlocation = geolocator.geocode(\"Liwa, Abu Dhabi, UAE\")\n\nif location:\n    lat, lon = location.latitude, location.longitude\n    print(f\"Liwa coordinates: {lat}, {lon}\")\nelse:\n    # Fallback coordinates for Liwa Oasis area\n    lat, lon = 23.1333, 53.7667\n    print(\"Using fallback coordinates for Liwa area\")\n\n# Set radius to 3 km as specified\nradius = 3000  # meters\n\ntry:\n    # Create a figure with high resolution\n    fig, ax = plt.subplots(figsize=(16, 16), dpi=300)\n    \n    # Try to get road network\n    try:\n        G = ox.graph_from_point((lat, lon), dist=radius, network_type='all')\n        # Plot the road network\n        ox.plot_graph(G, ax=ax, node_size=0, edge_color='#666666', edge_linewidth=0.5, \n                     show=False, close=False, bgcolor='white')\n    except Exception as e:\n        print(f\"Could not fetch road network: {e}\")\n    \n    # Try to get additional features like buildings and landuse\n    try:\n        # Get buildings\n        buildings = ox.features_from_point((lat, lon), tags={'building': True}, dist=radius)\n        if not buildings.empty:\n            buildings.plot(ax=ax, color='lightgray', alpha=0.7, edgecolor='gray', linewidth=0.5)\n    except Exception as e:\n        print(f\"Could not fetch buildings: {e}\")\n    \n    try:\n        # Get natural features\n        natural = ox.features_from_point((lat, lon), tags={'natural': True}, dist=radius)\n        if not natural.empty:\n            natural.plot(ax=ax, color='lightgreen', alpha=0.6, edgecolor='darkgreen', linewidth=0.5)\n    except Exception as e:\n        print(f\"Could not fetch natural features: {e}\")\n    \n    try:\n        # Get water features\n        water = ox.features_from_point((lat, lon), tags={'natural': 'water'}, dist=radius)\n        if not water.empty:\n            water.plot(ax=ax, color='lightblue', alpha=0.8, edgecolor='blue', linewidth=0.5)\n    except Exception as e:\n        print(f\"Could not fetch water features: {e}\")\n    \n    # Calculate bounds for the map\n    earth_radius = 6371000  # meters\n    lat_offset = (radius / earth_radius) * (180 / np.pi)\n    lon_offset = (radius / earth_radius) * (180 / np.pi) / np.cos(np.radians(lat))\n    \n    # Set map bounds\n    north = lat + lat_offset\n    south = lat - lat_offset\n    east = lon + lon_offset\n    west = lon - lon_offset\n    \n    ax.set_xlim(west, east)\n    ax.set_ylim(south, north)\n    \n    # Add basemap using contextily\n    try:\n        ctx.add_basemap(ax, crs='EPSG:4326', source=ctx.providers.OpenStreetMap.Mapnik, alpha=0.7)\n    except Exception as e:\n        print(f\"Could not add basemap: {e}\")\n        # Set a simple background color\n        ax.set_facecolor('lightgray')\n    \n    # Mark the center point\n    ax.plot(lon, lat, 'ro', markersize=8, markerfacecolor='red', markeredgecolor='darkred', \n            markeredgewidth=2, label='Liwa Center')\n    \n    # Add title and labels\n    ax.set_title(f'Liwa, Abu Dhabi - Base Map (3 km radius)\\nCoordinates: {lat:.4f}, {lon:.4f}', \n                fontsize=16, fontweight='bold', pad=20)\n    ax.set_xlabel('Longitude', fontsize=12)\n    ax.set_ylabel('Latitude', fontsize=12)\n    \n    # Add grid\n    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)\n    \n    # Add legend\n    ax.legend(loc='upper right', fontsize=10)\n    \n    # Add scale bar (approximate)\n    scale_length = 1000  # 1 km in meters\n    scale_lon = scale_length / (earth_radius * np.cos(np.radians(lat))) * (180 / np.pi)\n    scale_x = west + (east - west) * 0.05\n    scale_y = south + (north - south) * 0.05\n    ax.plot([scale_x, scale_x + scale_lon], [scale_y, scale_y], 'k-', linewidth=3)\n    ax.text(scale_x + scale_lon/2, scale_y + (north - south) * 0.02, '1 km', \n            ha='center', va='bottom', fontsize=10, fontweight='bold')\n    \n    # Ensure equal aspect ratio\n    ax.set_aspect('equal')\n    \n    plt.tight_layout()\n    \n    # Save the map\n    plt.savefig('liwa_base_map.png', dpi=300, bbox_inches='tight', \n                facecolor='white', edgecolor='none')\n    \n    print(\"Base map saved as 'liwa_base_map.png'\")\n    print(f\"Map covers {radius/1000} km radius around Liwa, Abu Dhabi\")\n    print(\"This base map is ready for your eco-friendly suburban district design planning!\")\n    \n    plt.show()\n\nexcept Exception as e:\n    print(f\"Error creating map: {e}\")\n    \n    # Fallback: Create a simple coordinate-based map\n    fig, ax = plt.subplots(figsize=(12, 12), dpi=300)\n    \n    # Calculate bounds\n    earth_radius = 6371000\n    lat_offset = (radius / earth_radius) * (180 / np.pi)\n    lon_offset = (radius / earth_radius) * (180 / np.pi) / np.cos(np.radians(lat))\n    \n    north = lat + lat_offset\n    south = lat - lat_offset\n    east = lon + lon_offset\n    west = lon - lon_offset\n    \n    # Create a simple grid background\n    ax.set_xlim(west, east)\n    ax.set_ylim(south, north)\n    ax.set_facecolor('lightbeige')\n    ax.grid(True, alpha=0.5, linestyle='-', linewidth=0.5)\n    \n    # Mark center\n    ax.plot(lon, lat, 'ro', markersize=10, label='Liwa Center')\n    \n    # Add circle to show radius\n    circle = plt.Circle((lon, lat), lat_offset, fill=False, color='red', linestyle='--', linewidth=2)\n    ax.add_patch(circle)\n    \n    ax.set_title(f'Liwa, Abu Dhabi - Base Map (3 km radius)\\nCoordinates: {lat:.4f}, {lon:.4f}', \n                fontsize=14, fontweight='bold')\n    ax.set_xlabel('Longitude')\n    ax.set_ylabel('Latitude')\n    ax.legend()\n    ax.set_aspect('equal')\n    \n    plt.tight_layout()\n    plt.savefig('liwa_base_map.png', dpi=300, bbox_inches='tight')\n    print(\"Fallback base map created and saved as 'liwa_base_map.png'\")",
    "map_image_path": "https://hackathon-planit.s3.amazonaws.com/initial_maps/liwa_base_map.png?AWSAccessKeyId=ASIA2K4GQ63SXVLVORYC&Signature=vt8gHn2pb3%2FQytG01aVZeobgwHU%3D&x-amz-security-token=FwoGZXIvYXdzEEkaDKyF0iPAgRIz7yhhpyK%2FAXvGP7Y46hsFuTqBTPpmtKRnA5W4UH6LO5rb%2B8OBX66WHUsiojY75tMypgVudqVzSisnItOLGSJ2XDdxUHHdjwKBqP%2BUYVHKZI2I%2BLAdc5Yk4Sx94gHYFbufuXI17Cnty8Dr9ngRgfq7JEgaE179icaQ%2BhmAjsVYZadyAoaOjAMOlxnlWupXmfNDzCFk9mr86lnB04cGHtwRbXvLJEZFMYQgdbVeEiJrZy6sQ%2BZy3k4yU0WUxPfzE0XhwMnTpVEYKMjFnccGMi3xjSeA4P0ckwWJrwLXmtGV8c%2FU2aSJ9ufnTKI2xtlEtmFjZxtVfmRrCjffeac%3D&Expires=1760081081"
}

class MapContext(BaseModel):
    existing_features: List[str]
    needed_features: List[str]
    recommended_tools: List[str]
    context_summary: str


def interpret_map_output(map_output: dict):
    """Takes output from map_generator() and analyzes it with a second agent."""
    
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

    final_response = {
        "existing_features": response.existing_features,
        "needed_features": response.needed_features,
        "recommended_tools": response.recommended_tools,
        "context_summary": response.context_summary
    }

    return json.dumps(final_response, indent=4)

res = interpret_map_output(output)

print(res)