
import OpenSeadragon from "openseadragon";
import { useEffect, useRef } from "react";

import openSeadragonConfig from "../config/openseadragon.config";

function PixelMap() {
    const viewerRef = useRef(null);
    const elementRef = useRef(null);

    useEffect(() => {
        if (!elementRef.current) return;

        const viewer = OpenSeadragon({
            ...openSeadragonConfig,
            element: elementRef.current,

            // Deep Zoom image served by FastAPI
            tileSources: "/api/maps/indiranagar/dzi",

            // Viewer behaviour
            showNavigator: true,
            showNavigationControl: true,
            visibilityRatio: 1,
            constrainDuringPan: true,

            // Animation
            animationTime: 0.8,
            blendTime: 0.2,
        });

        viewerRef.current = viewer;

        return () => {
            viewer.destroy();
            viewerRef.current = null;
        };
    }, []);

    return (
        <div
            ref={elementRef}
            style={{
                width: "100%",
                height: "100vh",
                background: "#F0EBDD",
                overflow: "hidden",
            }}
        />
    );
}

export default PixelMap;
