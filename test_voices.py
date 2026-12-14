import unittest
from unittest.mock import Mock
import numpy as np
import engine, voices as v

class Shared(unittest.TestCase):
    def test_sources(self):
        p=Mock()
        self.assertEqual(len(v.devices(p,v.SYSTEM)),1)
        p.get_default_input_device_info.assert_not_called()
        p.reset_mock()
        self.assertEqual(len(v.devices(p,v.MIC)),1)
        p.get_default_wasapi_loopback.assert_not_called()
        self.assertEqual(len(v.devices(p,v.BOTH)),2)

    def test_session(self):
        x=Mock()
        m=v.Matcher(x)
        pcm=np.full(16000,1200,dtype='<i2').tobytes()
        self.assertIsNone(m.identify(pcm,16000,180))
        self.assertIsNone(m.reference)
        x.compute.side_effect=[[1,0],[2,0],[0,1],[.35,.95],[1,0],[0,1]]
        self.assertIsNone(m.identify(pcm*4,16000,180))
        self.assertEqual(m.identify(pcm,16000,180),engine.LOCAL)
        self.assertEqual(m.identify(pcm,16000,180),engine.REMOTE)
        for clip in (pcm,pcm*4,pcm[:16000]):
            self.assertEqual(m.identify(clip,16000,180),v.UNKNOWN)
        self.assertFalse(engine.triggers(v.UNKNOWN,'Why?'))
