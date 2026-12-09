"""Check the shipped CUR files, role mappings, and installer consistency."""
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from cursor_format import read_cur
from build_cursors import HOTSPOTS, MAPPING, SIZES


class CursorTests(unittest.TestCase):
    def test_role_mapping(self):
        manifest = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(len(manifest), 17)
        self.assertEqual(len({entry['role'] for entry in manifest}), 17)
        self.assertEqual({entry['file'] for entry in manifest},
                         {path.name for path in (ROOT / 'cursors').glob('*.cur')})
        self.assertEqual([(entry['role'], entry['file'], entry['artwork_index']) for entry in manifest],
                         [(role, file, index) for role, file, _, index, _, _ in MAPPING])
        script = (ROOT / 'manage-cursors.ps1').read_text(encoding='utf-8-sig')
        self.assertEqual(re.findall(r"(\w+)='([a-z_]+\.cur)'", script),
                         [(role, file) for role, file, *_ in MAPPING])

    def test_frames_and_hotspots(self):
        for role, filename, _, _, symbol, _ in MAPPING:
            with self.subTest(role=role):
                frames = read_cur(ROOT / 'cursors' / filename)
                self.assertEqual([frame.image.width for frame in frames], list(SIZES))
                for frame, size in zip(frames, SIZES):
                    self.assertEqual(frame.image.size, (size, size))
                    expected = tuple(min(size - 1, max(0, round((v + .5) * size / 128 - .5)))
                                     for v in HOTSPOTS[symbol])
                    self.assertEqual(frame.hotspot, expected)
                    self.assertIsNotNone(frame.image.getchannel('A').getbbox())
                    self.assertGreater(frame.image.getchannel('A').getextrema()[1], 0)

    def test_favorite_assignments(self):
        roles = {role: index for role, _, _, index, _, _ in MAPPING}
        self.assertEqual(roles['Arrow'], 1)
        self.assertEqual(roles['IBeam'], 7)
        self.assertEqual(roles['Hand'], 12)
        self.assertEqual(roles['SizeAll'], 8)
        for role in ('SizeNS', 'SizeWE', 'SizeNWSE', 'SizeNESW'):
            self.assertEqual(roles[role], 5)


if __name__ == '__main__':
    unittest.main()
