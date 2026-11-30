"""The aircraft atlas layout (1024 px; x0, y0, x1, y1), shared by paint_aircraft.py and aircraft_build.py."""
BOX = {
    'hull': (0, 0, 1024, 128), 'airliner': (0, 128, 1024, 256), 'ad_starducks': (0, 256, 1024, 512), 'ad_burgerkong': (0, 512, 1024, 768),
    'jet_skin': (0, 768, 256, 1024), 'decal_navy': (256, 768, 512, 896), 'tail_logo': (256, 896, 512, 1024),
    'gondola': (512, 768, 640, 896), 'fin': (640, 768, 768, 896), 'engine': (768, 768, 896, 896), 'canopy': (896, 768, 1024, 896),
    'dark': (512, 896, 640, 1024), 'metal': (640, 896, 768, 1024), 'white': (768, 896, 896, 1024),
    'nav_red': (896, 896, 960, 960), 'nav_green': (960, 896, 1024, 960), 'nav_white': (896, 960, 960, 1024), 'nozzle_glow': (960, 960, 1024, 1024),
}
