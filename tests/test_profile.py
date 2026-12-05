import copy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from generate_profile import Builder, generate
from validate_assets import Images, validate_config, FORBIDDEN_REPOS, FORBIDDEN_CONTENT
from validate_links import classify


class ProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config=json.loads((ROOT/'profile.config.json').read_text())
        cls.files=generate()
        cls.readme=cls.files[Path('README.md')]
        cls.parser=Images();cls.parser.feed(cls.readme)

    def test_exact_collections(self):
        self.assertEqual([],validate_config(self.config))
        self.assertEqual(4,len(self.config['liveProducts']))
        self.assertEqual(5,len(self.config['engineeringProjects']))

    def test_live_source_is_rejected(self):
        c=copy.deepcopy(self.config);c['liveProducts'][0]['repository']='https://github.com/example/private'
        self.assertTrue(validate_config(c))

    def test_private_source_is_rejected_anywhere_in_config(self):
        c=copy.deepcopy(self.config);c['identity']['extra']='https://github.com/Alok-Yadav25/'+'CODEATLAS'
        self.assertTrue(validate_config(c))

    def test_destinations_are_unique_and_correct(self):
        for p in self.config['liveProducts']:self.assertEqual(1,self.parser.links.count(p['website']))
        for p in self.config['engineeringProjects']:self.assertEqual(1,self.parser.links.count(p['repository']))

    def test_primary_cta_and_native_navigation(self):
        self.assertEqual(2,self.parser.links.count(self.config['identity']['portfolio']))
        for anchor in ['#user-content-live-products','#user-content-engineering-showcase']:self.assertIn(anchor,self.parser.links)

    def test_removed_content_absent(self):
        self.assertIsNone(FORBIDDEN_CONTENT.search(self.readme))
        self.assertNotIn('<details',self.readme)
        self.assertIsNone(FORBIDDEN_REPOS.search(self.readme))

    def test_every_project_has_four_variants(self):
        for collection,key in [('live-products','liveProducts'),('engineering','engineeringProjects')]:
            for p in self.config[key]:
                for theme in ['dark','light']:
                    for size in ['', '-mobile']:
                        self.assertIn(Path(f'assets/profile/{collection}/{p["asset"]}{size}-{theme}.svg'),self.files)

    def test_all_assets_are_referenced(self):
        self.assertEqual({str(p) for p in self.files if p.suffix=='.svg'}, {r.removeprefix('./') for r in self.parser.refs})

    def test_no_dates_or_network_dependencies_in_generation(self):
        source=(ROOT/'scripts/generate_profile.py').read_text()
        for name in ['urllib','requests','datetime','GITHUB_TOKEN','GH_TOKEN']:self.assertNotIn(name,source)

    def test_card_text_is_escaped(self):
        c=copy.deepcopy(self.config);c['liveProducts'][0]['title']='CODE <ATLAS> & "evidence"'
        f=Builder(c).build();card=f[Path('assets/profile/live-products/codeatlas-dark.svg')]
        self.assertIn('CODE &lt;ATLAS&gt; &amp; &quot;evidence&quot;',card)
        self.assertNotIn('<ATLAS>',card)

    def test_missing_or_reordered_projects_fail(self):
        c=copy.deepcopy(self.config);c['engineeringProjects'].pop()
        self.assertTrue(validate_config(c))
        c=copy.deepcopy(self.config);c['liveProducts'].reverse()
        self.assertTrue(validate_config(c))

    def test_link_failure_semantics(self):
        self.assertEqual('fail',classify(404));self.assertEqual('fail',classify(410))
        for code in [401,403,429,999]:self.assertEqual('restricted',classify(code))
        for code in [0,500,502,503]:self.assertEqual('transient',classify(code))
        self.assertEqual('pass',classify(200))

    def test_workflow_is_read_only_and_unscheduled(self):
        workflow=(ROOT/'.github/workflows/profile-build.yml').read_text()
        self.assertIn('contents: read',workflow)
        self.assertIn('workflow_dispatch:',workflow)
        self.assertNotIn('schedule:',workflow)
        for operation in ['git push','git commit','contents: write','secrets.']:self.assertNotIn(operation,workflow)


if __name__=='__main__':unittest.main()
