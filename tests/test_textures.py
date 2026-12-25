"""An export is whole: a texture that a model names and the folder does not hold is said by name."""
import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import textures
class Whole(unittest.TestCase):
    def test_a_missing_texture_is_named(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);(d/'a.nif').write_bytes(b'\0textures\\Argonia\\Gideon\\Leafcards.dds\0textures\\Argonia\\Gideon\\oak_n.dds\0');(d/'oak_n.dds').write_bytes(b'')
            self.assertEqual(textures.named(d),{'leafcards','oak_n'});self.assertEqual(textures.missing(d),{'leafcards'})
if __name__=='__main__':unittest.main()
