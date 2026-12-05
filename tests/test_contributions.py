import copy
import sys
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from contribution_calendar import render_calendar,validate_calendar
from refresh_contributions import calendar_window
from datetime import datetime, timezone


class ContributionTests(unittest.TestCase):
    def test_refresh_includes_indian_date_before_utc_midnight(self):
        window=calendar_window(datetime(2026,12,5,19,18,tzinfo=timezone.utc))
        self.assertEqual('2026-12-06T23:59:59Z',window['to'])
        self.assertEqual('2025-12-06T23:59:59Z',window['from'])

    def test_refresh_before_indian_midnight(self):
        self.assertEqual('2026-12-05T23:59:59Z',calendar_window(datetime(2026,12,5,18,0,tzinfo=timezone.utc))['to'])

    def calendar(self,counts):
        return {'totalContributions':sum(counts),'weeks':[{'contributionDays':[{'date':f'2026-12-{i+1:02d}','contributionCount':n} for i,n in enumerate(counts)]}]}

    def test_zero_activity_renders(self):
        svg=render_calendar(self.calendar([0,0]),'dark')
        ET.fromstring(svg)
        self.assertIn('0 real contributions',svg)
        self.assertEqual(2,svg.count('class="tile"'))

    def test_actual_counts_and_dates(self):
        svg=render_calendar(self.calendar([0,3,9]),'light')
        self.assertIn('12 real contributions across 2 active days',svg)
        self.assertIn('2026-12-03: 9 contributions',svg)
        self.assertEqual(3,svg.count('class="tile"'))

    def test_corrupt_total_is_rejected(self):
        c=self.calendar([2]);c['totalContributions']=9
        with self.assertRaises(ValueError):validate_calendar(c)

    def test_duplicate_date_is_rejected(self):
        c=self.calendar([1]);c['weeks'][0]['contributionDays']*=2;c['totalContributions']=2
        with self.assertRaises(ValueError):validate_calendar(c)

    def test_negative_count_is_rejected(self):
        with self.assertRaises(ValueError):validate_calendar(self.calendar([-1]))

    def test_calendar_is_last_section(self):
        text=(ROOT/'README.md').read_text()
        self.assertGreater(text.index('## Contributions calendar'),text.index('## Connect'))


if __name__=='__main__':unittest.main()
