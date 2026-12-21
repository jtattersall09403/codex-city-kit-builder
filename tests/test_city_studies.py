"""The shared city and outdoor briefs survive composition, saving and audit."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REVIEW = Path(__file__).resolve().parents[1] / 'review'
sys.path.insert(0, str(REVIEW))
import study_prompt as prompt


class CityStudies(unittest.TestCase):
    def test_earlier_briefs(self):
        self.assertTrue(prompt.valid(f'{prompt.LEGACY} quay. {prompt.DETAIL}'))
        for reference in (True, False):
            text = prompt.compose('quay', reference=reference)
            self.assertTrue(prompt.valid(text))
            self.assertFalse(prompt.valid(text, 'city'))
            self.assertFalse(prompt.valid(text, 'space'))
            self.assertNotIn('party walls', text)

    def test_dressing_and_place_survive_all_views(self):
        for reference in (True, False):
            for view in (None, 'city', 'space'):
                text = prompt.compose('fish court', False, reference, 'Dressed basalt', 'bronze scale', view)
                self.assertTrue(prompt.valid(text, view))
                self.assertIn('Dressed basalt. fish court.', text)
                self.assertEqual(text.count('bronze scale'), 1)
                self.assertIn('unoccupied', text)

    def test_distinct_view_instructions(self):
        city = prompt.compose('harbour', view='city')
        space = prompt.compose('landing', view='space')
        for word in ('party walls', 'corners', 'alley', 'yard', 'activity'):
            self.assertIn(word, city)
        for word in ('eye height', 'entrances', 'drainage'):
            self.assertIn(word, space)
        for text in (city, space):
            for word in ('focal feature', 'ground material', 'permanent dressing', 'clear route'):
                self.assertIn(word, text)

    def test_cli_audit_requires_matching_view(self):
        def cli(*args):
            return subprocess.run([sys.executable, str(REVIEW / 'study_prompt.py'), *args],
                                  text=True, capture_output=True)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'brief.txt'
            for mode, other in (('--city', '--space'), ('--space', '--city')):
                result = cli(mode, 'quay', '--reference', '--dressing', 'bollard')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('bollard', result.stdout)
                path.write_text(result.stdout)
                self.assertEqual(cli(mode, '--check', path).returncode, 0)
                self.assertEqual(cli(other, '--check', path).returncode, 2)
            self.assertEqual(cli('--city', '--space', 'quay').returncode, 2)


if __name__ == '__main__':
    unittest.main()
