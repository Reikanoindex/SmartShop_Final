export async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
      credentials: "same-origin",
      ...options,
    });
  
    if (response.status === 403) {
      throw new Error("Please refresh the page and try again.");
    }
  
    const contentType = response.headers.get("content-type") || "";
  
    if (!contentType.includes("application/json")) {
      throw new Error(
        `Unexpected server response (${response.status}). Check the Django terminal.`
      );
    }
  
    const data = await response.json();
  
    if (!response.ok) {
      throw new Error(data.error || "Unable to complete your request.");
    }
  
    return data;
  }
  
  export async function apiPost(url, values = {}) {
    const csrfData = await apiRequest("/api/csrf/");
  
    if (typeof csrfData.csrfToken !== "string") {
      throw new Error("Please refresh the page and try again.");
    }
  
    return apiRequest(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
        "X-CSRFToken": csrfData.csrfToken,
      },
      body: new URLSearchParams(values),
    });
  }