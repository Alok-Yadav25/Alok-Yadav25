from pathlib import Path
import re
import sys
import unittest
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from generate_profile import generate
from validate_assets import validate,contrast


class AssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.files=generate()

    def test_complete_validation(self):self.assertEqual([],validate(ROOT))

    def test_deterministic_output(self):self.assertEqual(self.files,generate())

    def test_all_essential_text_has_static_fallback(self):
        for rel,value in self.files.items():
            if rel.suffix!='.svg':continue
            e=ET.fromstring(value)
            self.assertIsNotNone(e.find('{http://www.w3.org/2000/svg}title'))
            self.assertIsNotNone(e.find('{http://www.w3.org/2000/svg}desc'))
            self.assertIn('animation:none!important',value)
            self.assertNotRegex(value,r'(?<![-\w])opacity(?:\s*:\s*0\s*;|="0")')

    def test_bundled_font_licenses(self):
        for name in ['Cormorant-Garamond','Inter']:
            self.assertIn('SIL OPEN FONT LICENSE',(ROOT/f'assets/fonts/licenses/{name}-OFL.txt').read_text())

    def test_normal_text_contrast(self):
        self.assertGreater(contrast('#A7A9B8','#1B2035'),4.5)
        self.assertGreater(contrast('#5E6170','#EAEAF2'),4.5)

    def test_readme_preserves_essential_text_without_svg(self):
        value=self.files[Path('README.md')]
        for name in ['Alok Kumar Yadav','AI/ML Engineer','CODEATLAS','AUTOMATA','GENESIS','Reversed','REVIVA','DevPilot','VEIL','NEXUS','Pulse']:
            self.assertIn(name,value)


if __name__=='__main__':unittest.main()
