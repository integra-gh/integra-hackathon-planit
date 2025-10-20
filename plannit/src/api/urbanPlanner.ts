// export const API_BASE_URL = "http://localhost:8000";

export const API_BASE_URL = import.meta.env.NEXT_PUBLIC_API_URL

export async function fetchUrbanPlannerResponse(prompt: string, sessionId?: string) {
    const url = `${API_BASE_URL}/urban-planner${sessionId ? `?session_id=${sessionId}` : ""}`;
    const response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt }),
    });
  
    if (!response.ok) {
      throw new Error(`Server error: ${response.status}`);
    }
  
    const data = await response.json();
    return {
      session_id: data.session_id,
      final_text: data.final_text,
      final_map_url: data.final_map_url,
    };
  }
  
