# Move the current scene's timeline to a frame (for a picture): send.sh set_frame.py 16
ds = app.get_scene_manager().current_scene().domain_scene()
def mod(model, update, scene_updater, session):
    session.set_current_frame(int("__ARG__"))
ds.modify_update_with_session("frame __ARG__", mod)
