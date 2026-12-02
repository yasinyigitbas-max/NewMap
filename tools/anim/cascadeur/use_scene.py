# Make the scene with this name current (send.sh use_scene.py "untitled (2).casc"); the expression's value is the
# current scene's name after.
sm = app.get_scene_manager()
for s in list(sm.scenes()):
    if s.name() == "__ARG__":
        sm.set_current_scene(s)
