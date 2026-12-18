const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

async function apiFetch(
    endpoint,
    options = {}
) {

    const token =
        localStorage.getItem(
            "aria_token"
        );

    const headers = {
        ...(options.headers || {}),
    };

    if (!(options.body instanceof FormData)) {
        headers["Content-Type"] =
            "application/json";
    }

    if (token) {
        headers["Authorization"] =
            `Bearer ${token}`;
    }

    try {

        const response =
            await fetch(
                `${API_BASE_URL}${endpoint}`,
                {
                    ...options,
                    headers,
                }
            );

        const data =
            await response.json();

        if (!response.ok) {

    // Unauthorized
    if (response.status === 401) {

        localStorage.removeItem(
            "aria_token"
        );

        localStorage.removeItem(
            "aria_user"
        );

        window.location.href =
            "login.html";

        throw new Error(
            "Session expired"
        );
    }

    throw new Error(
        data.detail ||
        "API request failed"
    );
}

        return data;

    } catch (error) {

        console.error(
            "API ERROR:",
            error
        );

        throw error;
    }
}
window.apiFetch = apiFetch;