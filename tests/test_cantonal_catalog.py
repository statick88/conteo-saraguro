"""Verify Saraguro is the only catalog profile shipped by this repository."""
import json
import re
import unittest

from catalog_page import render_loja_page


class SaraguroCatalogTest(unittest.TestCase):
    def test_catalog_contains_only_saraguro(self):
        html = render_loja_page('saraguro').decode()
        payloads = {key: json.loads(value) for key, value in re.findall(
            r'<script id="([^"]+)" type="application/json">(.*?)</script>', html)}
        self.assertEqual(set(payloads), {'territory-data', 'installation-data', 'canton-media-data'})
        self.assertEqual([item['id'] for item in payloads['territory-data']['cantons']], ['305'])
        self.assertEqual(set(payloads['canton-media-data']), {'305'})
        self.assertEqual(html.count('data:image/jpeg;base64,'), 71)
        self.assertNotIn('TOMAS BUSTAMANTE', html)
        self.assertNotIn('<option value="province">', html)

    def test_foreign_profile_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Unsupported canton profile'):
            render_loja_page('macara')
