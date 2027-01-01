""".venv-bpy/bin/python cities/show-imperial-above/furn.py MODULE [space]     Only the furnishing of a scene's spaces, worked out and checked: seconds a space."""
import importlib, sys
import scenekit                                                                       # noqa: F401
S = importlib.import_module(sys.argv[1]).SCENE
for f in (S['outside'], *S['rooms']):
    if len(sys.argv) < 3 or f.__name__ == sys.argv[2]: f().write()
