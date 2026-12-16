"""BIP 340 official vectors 0 and 6 plus all three public test slots."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '06_Research_Tools'))
from solo_bip340 import FIELD, ORDER, fixture_key, fixture_sign, verify, word


class SchnorrVectors(unittest.TestCase):
    def test_published_vector_zero(self):
        pk = bytes.fromhex('F9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9')
        sig = bytes.fromhex('E907831F80848D1069A5371B402410364BDF1C5F8307B0084C55F1CE2DCA82152'
                            '5F66A4A85EA8B71E482A74F382D2CE5EBEEE8FDB2172F477DF4900D310536C0')
        self.assertEqual(pk, fixture_key(0))
        self.assertEqual(sig, fixture_sign(0, bytes(32)))
        self.assertTrue(verify(pk, bytes(32), sig))

    def test_published_negative_vector_six(self):
        pk = bytes.fromhex('DFF1D77F2A671C5F36183726DB2341BE58FEAE1DA2DECED843240F7B502BA659')
        msg = bytes.fromhex('243F6A8885A308D313198A2E03707344A4093822299F31D0082EFA98EC4E6C89')
        sig = bytes.fromhex('FFF97BD5755EEEA420453A14355235D382F6472F8568A18B2F057A1460297556'
                            '3CC27944640AC607CD107AE10923D9EF7A73C643E166BE5EBEAFA34B1AC553E2')
        self.assertFalse(verify(pk, msg, sig))

    def test_binding_and_range(self):
        for slot in range(3):
            sig = fixture_sign(slot, bytes(32))
            pk = fixture_key(slot)
            self.assertTrue(verify(pk, bytes(32), sig))
            self.assertFalse(verify(pk, word(1), sig))
            self.assertFalse(verify(pk, bytes(32), word(FIELD) + sig[32:]))
            self.assertFalse(verify(pk, bytes(32), sig[:32] + word(ORDER)))
