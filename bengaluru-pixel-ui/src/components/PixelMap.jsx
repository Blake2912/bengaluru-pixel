import OpenSeadragon from "openseadragon";
import { useEffect, useRef } from "react";

import openSeadragonConfig from "../config/openseadragon.config";

function PixelMap() {
    const viewerRef = useRef(null);
    const elementRef = useRef(null);

    useEffect(() => {
        viewerRef.current = OpenSeadragon({
            ...openSeadragonConfig,
            element: elementRef.current,
        });

        return () => viewerRef.current?.destroy();
    }, []);

    return (
        <div
            ref={elementRef}
            style={{
                width: "100%",
                height: "100vh",
                background: "#e5e5e5",
            }}
        />
    );
}

export default PixelMap;