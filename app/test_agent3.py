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

session = boto3.Session(
    region_name='us-east-1',
    profile_name='dev-cloud' 
)

bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    boto_session=session
)

# output_1 = {
#     "generated_code": "import matplotlib\nmatplotlib.use('Agg')\n\nimport matplotlib.pyplot as plt\nimport osmnx as ox\nimport contextily as ctx\nfrom geopy.geocoders import Nominatim\nimport geopandas as gpd\nfrom shapely.geometry import Point\nimport numpy as np\n\n# Geocode the location\ngeolocator = Nominatim(user_agent=\"map_generator\")\nlocation = geolocator.geocode(\"Al Kharmaa, Sharjah, UAE\")\n\nif location is None:\n    # Try alternative spellings\n    location = geolocator.geocode(\"Al Kharma, Sharjah, UAE\")\n    if location is None:\n        location = geolocator.geocode(\"Sharjah, UAE\")\n\nlat, lon = location.latitude, location.longitude\nprint(f\"Location found: {location.address}\")\nprint(f\"Coordinates: {lat}, {lon}\")\n\n# Set radius in meters (3 km = 3000 m)\nradius = 3000\n\n# Create a figure with high resolution\nfig, ax = plt.subplots(1, 1, figsize=(16, 16), dpi=300)\n\ntry:\n    # Get road network\n    G = ox.graph_from_point((lat, lon), dist=radius, network_type='all')\n    \n    # Convert to GeoDataFrame for plotting\n    edges = ox.graph_to_gdfs(G, nodes=False, edges=True)\n    \n    # Plot the road network\n    edges.plot(ax=ax, linewidth=0.5, color='gray', alpha=0.7)\n    \nexcept Exception as e:\n    print(f\"Could not retrieve road network: {e}\")\n\ntry:\n    # Get various map features\n    tags = {\n        'landuse': True,\n        'natural': True,\n        'waterway': True,\n        'water': True,\n        'building': True,\n        'amenity': True\n    }\n    \n    # Get features from the area\n    features = ox.features_from_point((lat, lon), tags, dist=radius)\n    \n    # Plot different feature types with different colors\n    if not features.empty:\n        # Water features\n        water_features = features[features['natural'].isin(['water']) | \n                                features['waterway'].notna() |\n                                features.get('water', pd.Series(dtype=object)).notna()]\n        if not water_features.empty:\n            water_features.plot(ax=ax, color='lightblue', alpha=0.6, edgecolor='blue', linewidth=0.3)\n        \n        # Green spaces and parks\n        green_features = features[features['landuse'].isin(['forest', 'grass', 'meadow', 'recreation_ground']) |\n                                features['natural'].isin(['grassland', 'scrub', 'wood']) |\n                                features['amenity'].isin(['park'])]\n        if not green_features.empty:\n            green_features.plot(ax=ax, color='lightgreen', alpha=0.6, edgecolor='darkgreen', linewidth=0.3)\n        \n        # Built-up areas\n        built_features = features[features['landuse'].isin(['residential', 'commercial', 'industrial', 'retail']) |\n                                features['building'].notna()]\n        if not built_features.empty:\n            built_features.plot(ax=ax, color='lightcoral', alpha=0.4, edgecolor='red', linewidth=0.2)\n            \nexcept Exception as e:\n    print(f\"Could not retrieve map features: {e}\")\n\n# Create a circle to show the area boundary\ncircle = Point(lon, lat).buffer(radius / 111320)  # Approximate conversion to degrees\ncircle_gdf = gpd.GeoDataFrame([1], geometry=[circle], crs='EPSG:4326')\ncircle_gdf.boundary.plot(ax=ax, color='red', linewidth=2, linestyle='--', alpha=0.8)\n\n# Set the extent of the map\nmargin = radius / 111320 * 1.1  # Add 10% margin\nax.set_xlim(lon - margin, lon + margin)\nax.set_ylim(lat - margin, lat + margin)\n\n# Add basemap using contextily\ntry:\n    # Convert to Web Mercator for contextily\n    circle_gdf_mercator = circle_gdf.to_crs(epsg=3857)\n    \n    # Get bounds in Web Mercator\n    minx, miny, maxx, maxy = circle_gdf_mercator.total_bounds\n    \n    # Add satellite imagery basemap\n    ctx.add_basemap(ax, crs='EPSG:4326', source=ctx.providers.Esri.WorldImagery, alpha=0.6)\n    \nexcept Exception as e:\n    print(f\"Could not add basemap: {e}\")\n    # Add a simple background color\n    ax.set_facecolor('lightgray')\n\n# Customize the plot\nax.set_title(f'Base Map: Al Kharmaa, Sharjah, UAE\\n3km Radius Area for Eco-Friendly Suburban District', \n             fontsize=16, fontweight='bold', pad=20)\nax.set_xlabel('Longitude', fontsize=12)\nax.set_ylabel('Latitude', fontsize=12)\n\n# Add grid\nax.grid(True, alpha=0.3)\n\n# Add scale indicator\nscale_length_deg = 1000 / 111320  # 1km in degrees\nax.plot([lon - margin + 0.01, lon - margin + 0.01 + scale_length_deg], \n        [lat - margin + 0.01, lat - margin + 0.01], \n        'k-', linewidth=3)\nax.text(lon - margin + 0.01 + scale_length_deg/2, lat - margin + 0.015, \n        '1 km', ha='center', fontsize=10, fontweight='bold')\n\n# Add north arrow\nax.annotate('N', xy=(lon + margin - 0.02, lat + margin - 0.02), \n            xytext=(lon + margin - 0.02, lat + margin - 0.05),\n            arrowprops=dict(arrowstyle='->', lw=2, color='black'),\n            fontsize=14, fontweight='bold', ha='center')\n\n# Remove axes ticks for cleaner look\nax.tick_params(axis='both', which='major', labelsize=10)\n\nplt.tight_layout()\n\n# Save the map as PNG\nplt.savefig('al_kharmaa_base_map_3km.png', dpi=300, bbox_inches='tight', \n            facecolor='white', edgecolor='none')\nprint(\"Base map saved as 'al_kharmaa_base_map_3km.png'\")\n\nplt.show()",
#     "map_image_path": "https://hackathon-planit.s3.amazonaws.com/initial_maps/al_kharmaa_base_map_3km.png?AWSAccessKeyId=ASIA2K4GQ63S356EHTHQ&Signature=ZKTOSQ7UqQF3Ake4wcQ57%2FHtJNw%3D&x-amz-security-token=FwoGZXIvYXdzEEwaDI41bcq7%2F6apTvQqCCK%2FAUHE9Neyjb57m%2BRD3BJL4MRRFvl5qwXWW3uxxD%2F1h4Vr4xk2rhvbcH9X5oGOMtSWajMmEQ%2BI28xxVvOsDxi4FRq%2FiW5aWLJk518ZKIzbAZF4jbpfPFms3l6TdtLvWYoyX%2BzHzzobGxUzpfgnS%2FXTj1i1DXHvVfeikK7rHeNw%2FIronMOAQW1murWvhsu9s6f4Nkkq%2Fy97%2F1xJgHL06FGmySpff2pceNvBsKOlP8H4nB2q9YYbnzZD%2BIYQWVwV3b3kKNSrnscGMi0UGGc5oEbFZvpE2UKK28eRwEvX6JhDPLSwHdpN6mSEHhZlW3Ia8hOtU1qKiCo%3D&Expires=1760094155"
# }

# output_2 = {
#     "location": "Al Qua'a, Abu Dhabi",
#     "radius_km": 3,
#     "existing_layers": [
#         "roads",
#         "buildings",
#         "water_features",
#         "landuse_zones",
#         "residential_areas",
#         "commercial_areas",
#         "industrial_areas",
#         "green_spaces"
#     ],
#     "required_layers": [
#         "villa_clusters",
#         "schools",
#         "parks",
#         "water_treatment_plant",
#         "eco_friendly_infrastructure",
#         "pedestrian_pathways",
#         "cycling_lanes",
#         "community_facilities"
#     ],
#     "constraints": {
#         "avoid_steep_terrain": 'true',
#         "use_existing_roads": 'true',
#         "add_roads": 'true',
#         "eco_friendly_design": 'true',
#         "suburban_density": 'true',
#         "water_management": 'true'
#     }
# }

# final_output = {
#     "map_context": output_2,
#     "map_generation": output_1
# }

# final_output = json.dumps(final_output, indent=4)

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

# res = final_map_output(final_output)

# print(res)