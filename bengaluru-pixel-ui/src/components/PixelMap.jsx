
import OpenSeadragon from "openseadragon";
import { useEffect, useRef, useState } from "react";

import openSeadragonConfig from "../config/openseadragon.config";
import { getAvailableMaps } from "../services/mapService";

function PixelMap() {
    const viewerRef = useRef(null);
    const elementRef = useRef(null);

    const [maps, setMaps] = useState([]);
    const [selectedArea, setSelectedArea] = useState("");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    // Fetch available maps when the component mounts
    useEffect(() => {
        async function loadMaps() {
            try {
                const availableMaps = await getAvailableMaps();

                setMaps(availableMaps);

                if (availableMaps.length > 0) {
                    setSelectedArea(availableMaps[0].id);
                }
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadMaps();
    }, []);

    // Initialize OpenSeadragon once the selected area is available
    useEffect(() => {
        if (!elementRef.current || !selectedArea) return;

        const viewer = OpenSeadragon({
            ...openSeadragonConfig,
            element: elementRef.current,
            tileSources: `/api/maps/${selectedArea}/dzi`,
        });

        viewerRef.current = viewer;

        viewer.addHandler("open", () => {
            console.log(`Loaded map: ${selectedArea}`);
        });

        viewer.addHandler("open-failed", (event) => {
            console.error("Map loading failed:", event.message);
        });

        return () => {
            viewer.destroy();
            viewerRef.current = null;
        };
    }, [selectedArea]);

    if (loading) {
        return <div>Loading available maps...</div>;
    }

    if (error) {
        return <div>Error: {error}</div>;
    }

    if (maps.length === 0) {
        return <div>No maps available.</div>;
    }

    return (
        <div style={{ width: "100%", height: "100vh", position: "relative" }}>
            {/* Area selector */}
            <div
                style={{
                    position: "absolute",
                    top: "64px",
                    left: "16px",
                    zIndex: 10,
                    background: "#fff",
                    padding: "10px 14px",
                    borderRadius: "8px",
                    boxShadow: "0 2px 8px rgba(0,0,0,0.15)",
                }}
            >
                <label htmlFor="area-selector">Map area: </label>

                <select
                    id="area-selector"
                    value={selectedArea}
                    onChange={(event) => setSelectedArea(event.target.value)}
                >
                    {maps.map((map) => (
                        <option key={map.id} value={map.id}>
                            {map.name}
                        </option>
                    ))}
                </select>
            </div>

            {/* OpenSeadragon viewer */}
            <div
                ref={elementRef}
                style={{
                    width: "100%",
                    height: "100%",
                    background: "#F0EBDD",
                }}
            />
        </div>
    );
}

export default PixelMap;
