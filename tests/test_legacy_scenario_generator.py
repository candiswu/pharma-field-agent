import copy
import tempfile
from pathlib import Path
import unittest

from legacy_scenario_generator import CATALOG, build, validate, validate_catalog, write_pilot


class PilotChecks(unittest.TestCase):
    def test_research_traceability(self):
        validate_catalog(CATALOG)
        broken = copy.deepcopy(CATALOG)
        broken['scenarios'][0]['source_ids'] = ['nonexistent']
        with self.assertRaisesRegex(ValueError, 'unknown source'):
            validate_catalog(broken)

    def test_reproducible(self):
        self.assertEqual(build(42), build(42))
        self.assertNotEqual(build(42)['activity'], build(43)['activity'])

    def test_valid(self):
        validate(build())

    def test_rejects_corruption(self):
        mutations = [
            lambda d: d['interactions'][0].update(hcp_id='missing'),
            lambda d: d['interactions'][0].update(note_available_datetime='2020-01-01T00:00:00Z'),
            lambda d: d['interactions'][0].update(scenario_id='leaked_answer'),
            lambda d: d['activity'][0].update(new_starts=-1),
            lambda d: d['activity'][0].update(data_available_at='2020-01-01T00:00:00Z'),
            lambda d: d['activity'].pop(),
            lambda d: d['generation_intent'].pop(),
        ]
        for mutate in mutations:
            with self.subTest(mutation=mutate):
                data = copy.deepcopy(build())
                mutate(data)
                with self.assertRaises(ValueError):
                    validate(data)

    def test_reproducible_files_and_protect_review_work(self):
        with tempfile.TemporaryDirectory() as temp:
            a, b = Path(temp)/'a', Path(temp)/'b'
            self.assertEqual(write_pilot(a)['sha256'], write_pilot(b)['sha256'])
            with self.assertRaisesRegex(ValueError, 'not empty'):
                write_pilot(a)


if __name__ == '__main__':
    unittest.main()
