"""Every space of the show by name, made once and kept."""
import importlib

SPACES = dict(JungleMouth="jungle:jungle_mouth", UnderJungle="jungle:under_jungle", StormPool="jungle:storm_pool")


def space(name):
    from base import built
    f, m = SPACES[name].split(":")
    mod = importlib.import_module(f)
    return built(name, getattr(mod, m), f)
