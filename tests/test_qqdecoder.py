import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import sync_qqdecoder as sync


class SupplementTests(unittest.TestCase):
    def test_unique_versions_only(self):
        arm = dict(platform='Linux', version='3.2.36.55648', arch='Arm', source_url='https://example.org/qq_arm64.deb?token=private')
        phone = dict(platform='Android', version='9.3.78.42415-Beta', channel='market')
        rows = sync.normalize({
            '537410794': [arm, arm],
            '537410793': [dict(arm, source_url='https://example.org/backup')],
            '537410795': [arm, dict(arm, arch='LoongArch')],
            '537410796': [arm, dict(arm, version='3.2.36.55539')],
            '537410797': [arm, phone],
            '537410798': [dict(phone, version='9.3.78')],
            '537410799': [dict(phone, version='4.1.0.4050')],
            '537398376': [phone],
            '537397083': [dict(platform='iOS', version='9.3.78.616', arch='Pad')],
        })
        self.assertEqual(rows, {
            '537410794': dict(platform='linux', version='3.2.36-55648', architecture='arm64'),
            '537410793': dict(platform='linux', version='3.2.36-55648', architecture='arm'),
            '537398376': dict(platform='mobile', version='9.3.78.42415'),
            '537397083': dict(platform='ios', version='9.3.78.616-iOS'),
        })

    def test_empty_feed_keeps_previous_file(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / 'qqdecoder.json'
            output.write_bytes(b'previous')
            with patch.object(sync, 'OUTPUT', output), patch.object(sync, 'urlopen', return_value=io.BytesIO(b'{}')):
                with self.assertRaises(ValueError):
                    sync.main()
            self.assertEqual(output.read_bytes(), b'previous')
