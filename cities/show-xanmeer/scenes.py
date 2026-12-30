"""The scenes and their rooms by name: get(name) gives (place, whether it is a room, the hour, its furnished folder)."""
import functools

from place import HERE

HOUR = dict(temple='morning')


@functools.lru_cache(None)
def get(name):
    import temple
    f, room = dict(temple=(temple.outdoors, None), WaterHall=(temple.hall, 'WaterHall'))[name]; d = HERE/'draft/rooms'/name
    return f(), room, HOUR.get(name, 'day'), d if (d/'furnish.json').exists() else None
