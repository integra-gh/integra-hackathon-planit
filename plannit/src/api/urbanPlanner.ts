// export const API_BASE_URL = "http://localhost:8000";

export const API_BASE_URL = import.meta.env.VITE_API_URL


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

  export async function plannitLogin(userName: string, password: string) {
    const url = `${API_BASE_URL}/auth/signin`;
    console.log("Logging in with URL:", url);
    const response = await fetch(url, {
        method: "POST",
        headers: { 
            "Content-Type": "application/json",
            "Accept": "application/json" // Added as per the curl command
        },
        body: JSON.stringify({ 
            // The request body must contain username and password
            username: userName, 
            password: password 
        }),
    });
  
    if (!response.ok) {
      throw new Error(`Login failed (${response.status}): ${errorDetail || response.statusText}`);
    }
  
    const data = await response.json();
    return {
      access_token: data.access_token,
      id_token: data.id_token,
      refresh_token: data.refresh_token,
    };
  }
  
