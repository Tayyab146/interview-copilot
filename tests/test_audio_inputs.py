import struct
import unittest
from contextlib import ExitStack
from unittest.mock import MagicMock, patch
import audio_inputs as audio
import voices


class AudioTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.sd = MagicMock()
        self.mic = dict(index=3, name='USB mic', default_samplerate=44100, max_input_channels=1)
        self.loop = dict(index=4, name='BlackHole 2ch', default_samplerate=48000, max_input_channels=2)
        self.sd.query_devices.side_effect = lambda kind=None: self.mic if kind else [self.mic,self.loop]

    def test_routes(self):
        for mode, roles in [(voices.SYSTEM,['Interviewer']), (voices.MIC,['Candidate']),
                            (voices.SPLIT,['Interviewer','Candidate']), (voices.BOTH,['Interviewer','Candidate'])]:
            inputs = audio.mac_inputs(self.sd, mode, self.stack)
            self.assertEqual([i[1] for i in inputs], roles)
            for _, role, rate, channels in inputs:
                self.assertEqual((rate,channels),(44100,1) if role=='Candidate' else (48000,2))

    def test_missing_loopback(self):
        self.loop['name']='Speakers'
        with self.assertRaisesRegex(audio.AudioSetupError,'BlackHole'):
            audio.mac_inputs(self.sd, voices.SYSTEM, self.stack)
        self.sd.RawInputStream.assert_not_called()
        audio.mac_inputs(self.sd, voices.MIC, self.stack)

    def test_duplicate_input(self):
        self.mic=self.loop
        with self.assertRaisesRegex(audio.AudioSetupError,'physical microphone'):
            audio.mac_inputs(self.sd, voices.SPLIT, self.stack)

    @patch('audio_inputs.sys.platform','darwin')
    def test_mac_mix(self):
        stream=MagicMock()
        stream.read.return_value=(struct.pack('<4h',0,200,32000,32000),False)
        self.assertEqual(audio.read_block(stream,2,2),struct.pack('<2h',100,32000))

    @patch('audio_inputs.sys.platform','win32')
    def test_windows(self):
        stream=MagicMock()
        stream.read.return_value=struct.pack('<4h',10,20,30,40)
        self.assertEqual(audio.read_block(stream,2,2),struct.pack('<2h',10,30))
        stream.read.assert_called_once_with(2,exception_on_overflow=False)
