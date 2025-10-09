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

session = boto3.Session(
    region_name='us-east-1',
    profile_name='dev-cloud' 
)

bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    boto_session=session
)

output_1 = {
    "generated_code": "import matplotlib\nmatplotlib.use('Agg')\n\nimport matplotlib.pyplot as plt\nimport osmnx as ox\nimport contextily as ctx\nfrom geopy.geocoders import Nominatim\nimport numpy as np\nimport warnings\nwarnings.filterwarnings('ignore')\n\n# Geocode Liwa, Abu Dhabi to get coordinates\ngeolocator = Nominatim(user_agent=\"map_generator\")\nlocation = geolocator.geocode(\"Liwa, Abu Dhabi, UAE\")\n\nif location:\n    lat, lon = location.latitude, location.longitude\n    print(f\"Liwa coordinates: {lat}, {lon}\")\nelse:\n    # Fallback coordinates for Liwa Oasis area\n    lat, lon = 23.1333, 53.7667\n    print(\"Using fallback coordinates for Liwa area\")\n\n# Set radius to 3 km as specified\nradius = 3000  # meters\n\ntry:\n    # Create a figure with high resolution\n    fig, ax = plt.subplots(figsize=(16, 16), dpi=300)\n    \n    # Try to get road network\n    try:\n        G = ox.graph_from_point((lat, lon), dist=radius, network_type='all')\n        # Plot the road network\n        ox.plot_graph(G, ax=ax, node_size=0, edge_color='#666666', edge_linewidth=0.5, \n                     show=False, close=False, bgcolor='white')\n    except Exception as e:\n        print(f\"Could not fetch road network: {e}\")\n    \n    # Try to get additional features like buildings and landuse\n    try:\n        # Get buildings\n        buildings = ox.features_from_point((lat, lon), tags={'building': True}, dist=radius)\n        if not buildings.empty:\n            buildings.plot(ax=ax, color='lightgray', alpha=0.7, edgecolor='gray', linewidth=0.5)\n    except Exception as e:\n        print(f\"Could not fetch buildings: {e}\")\n    \n    try:\n        # Get natural features\n        natural = ox.features_from_point((lat, lon), tags={'natural': True}, dist=radius)\n        if not natural.empty:\n            natural.plot(ax=ax, color='lightgreen', alpha=0.6, edgecolor='darkgreen', linewidth=0.5)\n    except Exception as e:\n        print(f\"Could not fetch natural features: {e}\")\n    \n    try:\n        # Get water features\n        water = ox.features_from_point((lat, lon), tags={'natural': 'water'}, dist=radius)\n        if not water.empty:\n            water.plot(ax=ax, color='lightblue', alpha=0.8, edgecolor='blue', linewidth=0.5)\n    except Exception as e:\n        print(f\"Could not fetch water features: {e}\")\n    \n    # Calculate bounds for the map\n    earth_radius = 6371000  # meters\n    lat_offset = (radius / earth_radius) * (180 / np.pi)\n    lon_offset = (radius / earth_radius) * (180 / np.pi) / np.cos(np.radians(lat))\n    \n    # Set map bounds\n    north = lat + lat_offset\n    south = lat - lat_offset\n    east = lon + lon_offset\n    west = lon - lon_offset\n    \n    ax.set_xlim(west, east)\n    ax.set_ylim(south, north)\n    \n    # Add basemap using contextily\n    try:\n        ctx.add_basemap(ax, crs='EPSG:4326', source=ctx.providers.OpenStreetMap.Mapnik, alpha=0.7)\n    except Exception as e:\n        print(f\"Could not add basemap: {e}\")\n        # Set a simple background color\n        ax.set_facecolor('lightgray')\n    \n    # Mark the center point\n    ax.plot(lon, lat, 'ro', markersize=8, markerfacecolor='red', markeredgecolor='darkred', \n            markeredgewidth=2, label='Liwa Center')\n    \n    # Add title and labels\n    ax.set_title(f'Liwa, Abu Dhabi - Base Map (3 km radius)\\nCoordinates: {lat:.4f}, {lon:.4f}', \n                fontsize=16, fontweight='bold', pad=20)\n    ax.set_xlabel('Longitude', fontsize=12)\n    ax.set_ylabel('Latitude', fontsize=12)\n    \n    # Add grid\n    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)\n    \n    # Add legend\n    ax.legend(loc='upper right', fontsize=10)\n    \n    # Add scale bar (approximate)\n    scale_length = 1000  # 1 km in meters\n    scale_lon = scale_length / (earth_radius * np.cos(np.radians(lat))) * (180 / np.pi)\n    scale_x = west + (east - west) * 0.05\n    scale_y = south + (north - south) * 0.05\n    ax.plot([scale_x, scale_x + scale_lon], [scale_y, scale_y], 'k-', linewidth=3)\n    ax.text(scale_x + scale_lon/2, scale_y + (north - south) * 0.02, '1 km', \n            ha='center', va='bottom', fontsize=10, fontweight='bold')\n    \n    # Ensure equal aspect ratio\n    ax.set_aspect('equal')\n    \n    plt.tight_layout()\n    \n    # Save the map\n    plt.savefig('liwa_base_map.png', dpi=300, bbox_inches='tight', \n                facecolor='white', edgecolor='none')\n    \n    print(\"Base map saved as 'liwa_base_map.png'\")\n    print(f\"Map covers {radius/1000} km radius around Liwa, Abu Dhabi\")\n    print(\"This base map is ready for your eco-friendly suburban district design planning!\")\n    \n    plt.show()\n\nexcept Exception as e:\n    print(f\"Error creating map: {e}\")\n    \n    # Fallback: Create a simple coordinate-based map\n    fig, ax = plt.subplots(figsize=(12, 12), dpi=300)\n    \n    # Calculate bounds\n    earth_radius = 6371000\n    lat_offset = (radius / earth_radius) * (180 / np.pi)\n    lon_offset = (radius / earth_radius) * (180 / np.pi) / np.cos(np.radians(lat))\n    \n    north = lat + lat_offset\n    south = lat - lat_offset\n    east = lon + lon_offset\n    west = lon - lon_offset\n    \n    # Create a simple grid background\n    ax.set_xlim(west, east)\n    ax.set_ylim(south, north)\n    ax.set_facecolor('lightbeige')\n    ax.grid(True, alpha=0.5, linestyle='-', linewidth=0.5)\n    \n    # Mark center\n    ax.plot(lon, lat, 'ro', markersize=10, label='Liwa Center')\n    \n    # Add circle to show radius\n    circle = plt.Circle((lon, lat), lat_offset, fill=False, color='red', linestyle='--', linewidth=2)\n    ax.add_patch(circle)\n    \n    ax.set_title(f'Liwa, Abu Dhabi - Base Map (3 km radius)\\nCoordinates: {lat:.4f}, {lon:.4f}', \n                fontsize=14, fontweight='bold')\n    ax.set_xlabel('Longitude')\n    ax.set_ylabel('Latitude')\n    ax.legend()\n    ax.set_aspect('equal')\n    \n    plt.tight_layout()\n    plt.savefig('liwa_base_map.png', dpi=300, bbox_inches='tight')\n    print(\"Fallback base map created and saved as 'liwa_base_map.png'\")"
}

output_2 = {
    "existing_features": [
        "Road network (all types)",
        "Buildings (residential/commercial structures)",
        "Natural features (vegetation, terrain)",
        "Water features",
        "Desert/arid landscape",
        "Basic infrastructure grid",
        "Geographic coordinates and scale reference",
        "3km radius coverage area"
    ],
    "needed_features": [
        "Villa clusters layout",
        "Two schools (primary/secondary)",
        "Three parks with eco-friendly design",
        "Water treatment plant",
        "Utility connections (water, electricity, sewage)",
        "Internal road network for residential areas",
        "Green corridors and landscaping",
        "Waste management facilities",
        "Community center",
        "Emergency services access"
    ],
    "recommended_tools": [
        "OSMnx for detailed road planning",
        "Geopandas for spatial analysis and zone planning",
        "Shapely for geometric calculations and cluster layouts",
        "Matplotlib/Folium for visualization overlays",
        "Rasterio for terrain analysis",
        "Scikit-learn for optimal facility placement",
        "NetworkX for infrastructure connectivity analysis",
        "Contextily for satellite imagery integration"
    ],
    "context_summary": "The base map shows the Liwa area in Abu Dhabi's desert region with existing sparse infrastructure including roads, scattered buildings, and natural features. The 3km radius area appears to be mostly undeveloped desert terrain with minimal existing development, making it suitable for planned suburban development. The desert environment requires special consideration for water management, sustainable building practices, and climate-appropriate landscaping. The location's remoteness means all essential services must be planned as part of the development."
}

final_output = {
    "map_context": output_2
    # "map_generation": output_1
}

final_output = json.dumps(final_output, indent=4)


map_gen_system_prompt = """
You are the Urban Planner Agent. Your task is to analyze a given base map from the location given by the user and produce Python code that simulates an *urban planning overlay*.

You will receive:
- A JSON object describing existing map features, context, and infrastructure.
- The original prompt from the user describing what needs to be built (villa clusters, schools, parks, water treatment plant, etc.).
- The URL of the base map image.

Your goal:
1. Understand what features exist already (roads, terrain, etc.).
2. Generate spatially plausible zones for the missing features (from `needed_features`).
3. Produce executable Python code that:
   - Uses the given base map image (or same coordinates if OSMnx is used again)
   - Adds overlay layers using geopandas, shapely, matplotlib, or folium
   - Places markers or polygons for:
     • Villa clusters (eg: multiple circular/square zones)
     • Schools (eg: 2 markers near main roads)
     • Parks (eg: 3 green zones near villas)
     • Water treatment plant (eg: 1 near periphery or water bodies)
     • Community and utility connections (icons or simple annotations)
   - Outputs a high-resolution html file for example in `<filename>.html`

Use these libraries as needed:
- osmnx, geopandas, shapely, matplotlib, folium, rasterio, networkx
- Interactive display so output in html format

Your code must:
- Be fully executable standalone
- Save the final map as `<filename>.html`

"""


class UrbanPlan(BaseModel):
    code: str

def final_map_output(urban_planner_input: dict):
    """Takes output from map_generator() and analyzes it with a second agent."""
    
    urban_agent = Agent(
        model=bedrock_model,
        system_prompt=map_gen_system_prompt,
        tools=[python_repl]
    )

    prompt = f"""
    Use this context:
    {urban_planner_input}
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
    bucket_name = "hackathon-planit"
    object_key = f"final_maps/{latest_html}"
    s3.upload_file(latest_html, bucket_name, object_key)

    image_s3_url = s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': bucket_name, 'Key': object_key},
        ExpiresIn=86400  
    )

    print("🔗 Generated presigned URL:", image_s3_url)

    final_response = {
        "final_image": image_s3_url
    }

    return json.dumps(final_response, indent=4)

res = final_map_output(final_output)

print(res)