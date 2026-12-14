import unittest,io,wave
from unittest.mock import patch,MagicMock
from threading import Event
import engine as e

class Tests(unittest.TestCase):
    def test_roles(self):
        self.assertFalse(e.triggers(e.LOCAL,'How would I fix it?'))
        self.assertTrue(e.triggers(e.REMOTE,'And why?'))
        self.assertFalse(e.triggers(e.REMOTE,'OK.'))

    def test_audio(self):
        g=e.Gate(80)
        silence=bytes(1600)
        for b in [silence]*30+[b'\x00\x10'*800]*6+[silence]*13:
            self.assertIsNone(g.feed(b))
        with wave.open(io.BytesIO(e.wav(g.feed(silence),16000))) as w:
            self.assertEqual(w.getnframes(),24*800)
            self.assertEqual(w.getframerate(),16000)

    def test_click(self):
        g=e.Gate(80)
        for b in [b'\x00\x10'*800]+[bytes(1600)]*20:
            self.assertIsNone(g.feed(b))

    @patch('engine.client')
    def test_stream(self,api):
        part=MagicMock()
        part.choices[0].delta.content='Check logs'
        stream=api.return_value.chat.completions.create.return_value
        stream.__iter__.return_value=[part]
        emit=MagicMock()
        e.answer('mock','Short','question',emit,Event())
        emit.assert_called_once_with('token','Check logs')
        stop=Event()
        stop.set()
        e.answer('mock','Short','question',emit,stop)
        self.assertEqual(emit.call_count,1)

    def test_quota(self):
        err=Exception()
        err.code='insufficient_quota'
        self.assertIn('billing',e.failure(err,'mock'))
        err.code='rate_limit_exceeded'
        self.assertIn('Wait',e.failure(err,'mock'))

    @patch('engine.client')
    def test_local(self,api):
        e.answer(None,'Short','question',MagicMock(),Event())
        api.assert_called_once_with(None)
        self.assertEqual(api.return_value.chat.completions.create.call_args.kwargs['model'],'qwen2.5:3b')

class QuestionTests(unittest.TestCase):
    def test_topic_change(self):
        history=[(e.REMOTE,q) for q in ('ecc','nccl tests','exp cude programming')]
        self.assertEqual(e.question_context('',history).splitlines(),
                         ['Current question (answer this alone):','Describe your experience with CUDA programming'])

    def test_followup(self):
        history=[(e.REMOTE,'ECC'),(e.REMOTE,'NCCL tests'),(e.LOCAL,'I check bandwidth'),
                 (e.REMOTE,'How do you verify that?'),(e.REMOTE,'commands?'),
                 (e.REMOTE,'thanks'),(e.LOCAL,'Okay')]
        text=e.question_context('Linux admin',history)
        self.assertNotIn('ECC',text)
        self.assertIn('NCCL tests',text)
        self.assertIn('I check bandwidth',text)
        self.assertTrue(text.endswith('commands?'))

    def test_no_question(self):
        self.assertFalse(e.question_context('',[(e.LOCAL,'hello'),(e.REMOTE,'ok')]))
