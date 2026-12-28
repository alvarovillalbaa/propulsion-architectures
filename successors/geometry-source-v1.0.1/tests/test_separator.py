"""Both separator views preserve original data lines; source matrix stays unread."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import views


def fixture(separator):
    return ('FIXTURE (fixture.dat)\nv1\nSimulation Date: fixture\n STATION CHORD TWIST\n (IN) (IN) (DEG) (IN**2)\n'+separator+
        '0 1 0 0 0 0 0 0 0 0 0 0 0 0\n1 2 0 0 0 0 0 0 0 0 0 0 0 0\n2 1 0 0 0 0 0 0 0 0 0 0 0 0\n\n'
        ' RADIUS: 2 PROPELLER RADIUS (IN)\n BLADES: 2 NUMBER OF BLADES\n').encode()


class Separator(unittest.TestCase):
    def test_no_separator_unchanged(self):
        spec = {'id': 'a', 'kind': 'apc', 'pair': 'fixture', 'label': 'FIXTURE'}
        a, sa = views.primary(fixture(''), spec); b, sb = views.independent(fixture(''), spec)
        self.assertEqual(a, b); self.assertIsNone(sa); self.assertIsNone(sb); self.assertEqual(a['rows'][0]['line'], 6)

    def test_one_separator_preserves_original_lines(self):
        spec = {'id': 'a', 'kind': 'apc', 'pair': 'fixture', 'label': 'FIXTURE'}
        a, sa = views.primary(fixture('\n'), spec); b, sb = views.independent(fixture('\n'), spec)
        self.assertEqual(a, b); self.assertEqual(sa, 6); self.assertEqual(sb, 6)
        self.assertEqual(a['rows'][0]['line'], 7); self.assertEqual(a['rows'][0]['record_id'], 'a:line:7')

    def test_multiple_separators_refused(self):
        for parser in [views.primary, views.independent]:
            with self.assertRaises(ValueError): parser(fixture('\n\n'), {'id': 'a', 'kind': 'apc', 'pair': 'fixture', 'label': 'FIXTURE'})

    def test_old_parsers_still_refuse(self):
        for parser in [views.primary_kernel.parse, views.independent_kernel.parse]:
            with self.assertRaises(ValueError): parser(fixture('\n'), {'id': 'a', 'kind': 'apc', 'pair': 'fixture', 'label': 'FIXTURE'})


if __name__ == '__main__': unittest.main()
