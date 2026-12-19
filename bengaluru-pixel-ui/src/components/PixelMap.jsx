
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
    const [mapLoading, setMapLoading] = useState(false);
    const [error, setError] = useState("");

    // Fetch available maps
    useEffect(() => {
        let cancelled = false;

        async function loadMaps() {
            try {
                console.log("[Maps] Fetching available maps...");

                const availableMaps = await getAvailableMaps();

                if (cancelled) return;

                console.log("[Maps] Available maps:", availableMaps);

                setMaps(availableMaps);

                if (availableMaps.length > 0) {
                    setSelectedArea(availableMaps[0].id);
                }
            } catch (err) {
                console.error("[Maps] Failed to fetch maps:", err);

                if (!cancelled) {
                    setError(err.message || "Failed to fetch maps");
                }
            } finally {
                if (!cancelled) {
                    setLoading(false);
                }
            }
        }

        loadMaps();

        return () => {
            cancelled = true;
        };
    }, []);

    // Initialize OpenSeadragon
    useEffect(() => {
        console.log("[Viewer] Initializing OpenSeadragon...");

        if (!elementRef.current) {
            console.error("[Viewer] Container element is missing");
            return;
        }

        const viewer = OpenSeadragon({
            ...openSeadragonConfig,
            element: elementRef.current,
        });

        viewerRef.current = viewer;

        console.log("[Viewer] OpenSeadragon initialized");

        return () => {
            console.log("[Viewer] Destroying OpenSeadragon");

            viewer.destroy();
            viewerRef.current = null;
        };
    }, []);

    // Open selected map
    useEffect(() => {
        const viewer = viewerRef.current;

        if (!viewer || !selectedArea) {
            return;
        }

        const dziUrl = `/api/maps/${selectedArea}/dzi`;

        console.log("[Map] Opening DZI:", dziUrl);

        setMapLoading(true);
        setError("");

        const handleOpen = () => {
            console.log("[Map] Map loaded:", selectedArea);
            setMapLoading(false);
        };

        const handleOpenFailed = (event) => {
            console.error("[Map] Failed to load DZI:", event);

            setMapLoading(false);
            setError(event.message || "Failed to load map");
        };

        viewer.addHandler("open", handleOpen);
        viewer.addHandler("open-failed", handleOpenFailed);

        viewer.open(dziUrl);

        return () => {
            viewer.removeHandler("open", handleOpen);
            viewer.removeHandler("open-failed", handleOpenFailed);
        };
    }, [selectedArea]);

    return (
        <div
            style={{
                width: "100%",
                height: "100vh",
                position: "relative",
                overflow: "hidden",
            }}
        >
            {/* OpenSeadragon container - always mounted */}
            <div
                ref={elementRef}
                style={{
                    width: "100%",
                    height: "100%",
                    background: "#F0EBDD",
                }}
            />

            {/* Controls */}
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
                <label htmlFor="area-selector">
                    Map area:{" "}
                </label>

                <select
                    id="area-selector"
                    value={selectedArea}
                    disabled={loading || maps.length === 0}
                    onChange={(event) => {
                        setSelectedArea(event.target.value);
                    }}
                >
                    {maps.map((map) => (
                        <option key={map.id} value={map.id}>
                            {map.name}
                        </option>
                    ))}
                </select>

                {loading && (
                    <span style={{ marginLeft: "10px" }}>
                        Fetching available maps...
                    </span>
                )}

                {mapLoading && (
                    <span style={{ marginLeft: "10px" }}>
                        Loading map...
                    </span>
                )}

                {!loading && maps.length === 0 && !error && (
                    <div>No maps available.</div>
                )}

                {error && (
                    <div style={{ color: "red", marginTop: "8px" }}>
                        {error}
                    </div>
                )}
            </div>
        </div>
    );
}

export default PixelMap;
