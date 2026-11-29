
const openSeadragonConfig = {
    prefixUrl: "/openseadragon/images/",

    showNavigator: true,
    showNavigationControl: true,

    animationTime: 0.8,
    blendTime: 0.1,

    minZoomLevel: 0.5,
    maxZoomLevel: 20,
    maxZoomPixelRatio: 2,

    visibilityRatio: 0.5,
    constrainDuringPan: true,

    gestureSettingsMouse: {
        clickToZoom: false,
        dblClickToZoom: true,
        dragToPan: true,
        scrollToZoom: true,
    },

    gestureSettingsTouch: {
        pinchToZoom: true,
        flickEnabled: true,
        dragToPan: true,
    },

    showFullPageControl: false,
    showHomeControl: true,
    showZoomControl: true,
};

export default openSeadragonConfig;
