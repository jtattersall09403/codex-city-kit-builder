"""Every space of the show by name, made once and kept."""
import importlib

SPACES = dict(FallStacks="falls:fall_stacks", ClamHouse="falls:clam_house", SternCabin="falls:stern_cabin", EarCave="falls:ear_cave",
              FeatherRock="feather:feather_rock", NestShaft="feather:nest_shaft", RoostHouse="feather:roost_in",
              BurnerYard="burnt:burner_yard", GlassHome="burnt:glass_home", GalleryHall="burnt:gallery_hall", FireGalleries="burnt:fire_galleries",
              JungleMouth="jungle:jungle_mouth", UnderJungle="jungle:under_jungle", LimeGallery="jungle:lime_gallery", StormPool="jungle:storm_pool")


def space(name):
    from base import built
    f, m = SPACES[name].split(":")
    mod = importlib.import_module(f)
    return built(name, getattr(mod, m), f)


def whole(name):
    """The space with its furniture and loose things."""
    import furnishing
    return furnishing.fill(space(name))
