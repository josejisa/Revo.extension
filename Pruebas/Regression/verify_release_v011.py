"""Offline integrity guard for the owner-selected v0.1.1 Multiple checkpoint."""
import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = {'Documentation/REVOMANAGER_RULES_REFERENCE.md': '8c6aa8097b1c852983967be9ade55b679e8a179442df2dcbd7cf343bf91e1203', 'Pruebas/Regression/test_match_workset.py': 'bd087cc29cc514e6bd6186e1c809acdc3556ac818a38c96160126353089fabf1', 'Revo.tab/Workset.panel/DisplayWorksets.pushbutton/bundle.yaml': 'cf985a481df1866d95e57f0637b2b9e161b7ce8e93c9913702b35c981e5a3510', 'Revo.tab/Workset.panel/DisplayWorksets.pushbutton/script.py': 'e47f5d0c074a811a6a0b1b6847ae34ea2fb60de91d48aaee35f54cee2602fee5', 'Revo.tab/Workset.panel/DisplayWorksets.pushbutton/ui.xaml': 'f60001a90902be0f2ebb686c4039bb0d969cd78d1edc1c1d3cf6687f2ce0d97b', 'Revo.tab/Workset.panel/MatchWorkset.pushbutton/bundle.yaml': 'ce1607a81bbf4c32b552bbee88c7807058dae1afb0ed6c57e1b41967557a1fe2', 'Revo.tab/Workset.panel/MatchWorkset.pushbutton/icon.dark.png': 'afeba4eb13631f04078270697118e6af68b76c339c9c7fbbf30c7fde4ec9bdcd', 'Revo.tab/Workset.panel/MatchWorkset.pushbutton/icon.png': 'ff1f139cbdeca8d180b32503f85c9ca94557d880350641d2e286e9d4c3a5227a', 'Revo.tab/Workset.panel/MatchWorkset.pushbutton/revo_match_workset_engine.py': '304834e64e21603dd47561fe59cf136849733939144f26c78184f98abe821164', 'Revo.tab/Workset.panel/MatchWorkset.pushbutton/script.py': '874f1b546f599d1946f9e9072345a76cfc8159f4b0a2da78a6398ee771e4398d'}

class ReleaseIntegrity(unittest.TestCase):
    def test_exact_approved_runtime_and_rule_snapshot(self):
        for path, digest in EXPECTED.items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)

    def test_version_and_contract(self):
        expected = {
            'readme.md': ('**Version:** `v0.1.1`', 'Finish ends the normal command'),
            'AI_CONTEXT.md': ('v0.1.1', 'Normal Finish terminates the command'),
            'PROMT.md': ('v0.1.1', 'No automatic migration'),
            'CHANGELOG.md': ('## [0.1.1]', '## [0.1.0]'),
            'Pruebas/VALIDATION.md': ('v0.1.1', 'terminates the normal command'),
        }
        for path, markers in expected.items():
            text = (ROOT / path).read_text(encoding='utf-8')
            for marker in markers:
                with self.subTest(path=path, marker=marker):
                    self.assertIn(marker, text)

    def test_normal_and_rectangle_flow_contract(self):
        source = (ROOT / 'Revo.tab/Workset.panel/MatchWorkset.pushbutton/script.py').read_text(encoding='utf-8')
        normal = source.split('if not rectangle_mode:', 1)[1].split('target_prompt = u\'Step 2/2: Drag rectangle', 1)[0]
        self.assertEqual(normal.count('pick_targets('), 1)
        self.assertEqual(normal.count('apply_match('), 1)
        self.assertNotIn('while ', normal)
        self.assertTrue(normal.rstrip().endswith('return'))
        self.assertIn('PickElementsByRectangle', source)
        self.assertIn('while True:', source)

if __name__ == '__main__':
    unittest.main(verbosity=2)
