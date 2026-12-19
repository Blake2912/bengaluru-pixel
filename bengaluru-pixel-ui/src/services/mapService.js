const API_BASE_URL = "/api";


export async function getAvailableMaps() {
    const response = await fetch(`${API_BASE_URL}/maps`);

    if (!response.ok) {
        throw new Error(`Failed to fetch available maps: ${response.status}`);
    }

    const data = await response.json();
    return data.maps;
}