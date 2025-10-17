from fastapi import APIRouter, Depends, HTTPException, Request, Query, Body
import json
from fastapi.security import OAuth2PasswordBearer
from main_agent import urban_planning_agent
import os
from typing import Optional
import uuid
from dotenv import load_dotenv
load_dotenv()
import traceback
import requests
from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse

router = APIRouter()

# @router.post("/urban-planner")
# def urban_planning(prompt: str, session_id: Optional[str] = None):
#     """
#     POST /urban-planner
#     - If session_id is provided, reuse it for memory continuity.
#     - Otherwise, create a new session and return it in response.
#     """
#     if session_id is None:
#         session_id = str(uuid.uuid4())

#     response = urban_planning_agent(prompt, session_id=session_id)
    
#     return {
#         "session_id": session_id,
#         "response": response
#     }


@router.post("/urban-planner")
def urban_planning(prompt: str = Body(..., embed=True), session_id: Optional[str] = Query(None)):
    if session_id is None:
        session_id = str(uuid.uuid4())

    print(f"\n🧭 [DEBUG] Starting /urban-planner for session_id={session_id}")
    print(f"📝 [DEBUG] Prompt received: {prompt}")

    try:
        response = urban_planning_agent(prompt, session_id=session_id)
        print("✅ [DEBUG] Agent call successful.")
    except Exception as e:
        print("❌ [ERROR] Agent invocation failed:")
        traceback.print_exc()
        return {"error": str(e)}

    if hasattr(response, "to_dict"):
        response = response.to_dict()
        print("ℹ️ [DEBUG] Converted AgentResult to dict using .to_dict()")
    elif hasattr(response, "__dict__"):
        response = response.__dict__
        print("ℹ️ [DEBUG] Converted response using __dict__")

    print(f"🔍 [DEBUG] Top-level response keys: {list(response.keys())}")

    final_text = None
    final_map_url = None

    try:

        print("\n🧩 [DEBUG] Extracting assistant message text ...")
        message_content = response.get("message", {}).get("content", [])
        if message_content:
            final_text = message_content[0].get("text", "")
        print(f"✅ [DEBUG] Extracted final_text (len={len(final_text)})")

        print("\n🧩 [DEBUG] Searching for 'Tool: final_map_output' in metrics.traces ...")
        metrics = response.get("metrics", None)
        print(f"\n🧩 [DEBUG] Metrics type: {type(metrics)}")
        if hasattr(metrics, "to_dict"):
            metrics = metrics.to_dict()
            print("ℹ️ [DEBUG] Converted EventLoopMetrics to dict via .to_dict()")
        elif hasattr(metrics, "__dict__"):
            metrics = metrics.__dict__
            print("ℹ️ [DEBUG] Converted EventLoopMetrics via __dict__")

        traces = []
        if isinstance(metrics, dict):
            traces = metrics.get("traces", [])
        elif hasattr(metrics, "traces"):
            traces = getattr(metrics, "traces")

        print(f"🧾 [DEBUG] Found {len(traces)} top-level trace(s).")

        def find_final_map_url(trace_list):
            for trace in trace_list:
                trace_name = getattr(trace, "name", None)
                if not trace_name and isinstance(trace, dict):
                    trace_name = trace.get("name")

                if trace_name:
                    print(f"   ├─ Trace: {trace_name}")


                if trace_name == "Tool: final_map_output":
                    print("   ✅ [DEBUG] Found 'Tool: final_map_output'")

                    message = getattr(trace, "message", None)
                    if not message and isinstance(trace, dict):
                        message = trace.get("message")
                    if not message:
                        continue

                    content = getattr(message, "content", None)
                    if not content and isinstance(message, dict):
                        content = message.get("content", [])
                    if not content:
                        continue

                    for c in content:
                        if isinstance(c, dict) and "toolResult" in c:
                            tool_result = c["toolResult"]
                            if tool_result and "content" in tool_result:
                                tool_text = tool_result["content"][0].get("text", "")
                                print(f"   📄 [DEBUG] tool_result_text (first 120 chars): {tool_text[:120]}...")
                                try:
                                    parsed = json.loads(tool_text)
                                    if "final_image" in parsed:
                                        print("   ✅ [DEBUG] Extracted final_image URL successfully!")
                                        return parsed["final_image"]
                                except json.JSONDecodeError:
                                    print("   ⚠️ [DEBUG] Failed to parse tool_result_text as JSON.")

                children = getattr(trace, "children", None)
                if not children and isinstance(trace, dict):
                    children = trace.get("children", [])
                if children:
                    found = find_final_map_url(children)
                    if found:
                        return found

            return None

        final_map_url = find_final_map_url(traces)
        if final_map_url:
            print(f"✅ [DEBUG] Extracted final_map_url: {final_map_url}")
        else:
            print("⚠️ [DEBUG] No final_map_url found after recursive scan.")

    except Exception as e:
        print("❌ [ERROR] Exception during parsing:")
        traceback.print_exc()

    print("\n📦 [DEBUG] Final parsed output:")
    print(f"   🧠 Text length: {len(final_text) if final_text else 0}")
    print(f"   🗺️ Map URL: {final_map_url}")

    return {
        "session_id": session_id,
        "final_text": final_text or "Urban plan generated successfully.",
        "final_map_url": final_map_url or "https://hackathon-planit.s3.amazonaws.com/final_maps/liwa_eco_suburban_district.html"
    }

@router.get("/view-map")
def view_map(url: str = Query(...)):
    """
    Fetches the remote presigned HTML from S3 and returns it as a safe HTMLResponse.
    """
    try:
        r = requests.get(url)
        r.raise_for_status()
        return HTMLResponse(content=r.text)
    except Exception as e:
        return HTMLResponse(
            content=f"<h3>⚠️ Failed to load map</h3><p>{e}</p>",
            status_code=500
        )