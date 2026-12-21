import unittest
from unittest.mock import Mock, patch, MagicMock
import engine as e

class AuthTests(unittest.TestCase):
    def test_paste(self):
        key='sk-proj-'+'a'*25
        for prefix in ('Bearer ', 'Authorization: Bearer ', 'OPENAI_API_KEY='):
            self.assertEqual(e.clean_key(prefix+'"'+key+'"'),key)
        for value in ('sk-***',key+key,'',key+' text'):
            with self.assertRaises(e.KeyFormatError):
                e.clean_key(value)

    def test_private_errors(self):
        for reason, label in [('IP not authorized','Network'),('organization','membership'),('incorrect API key','Key rejected'),('','Authentication')]:
            err=Exception(reason+' private-secret')
            err.status_code=401
            text=e.failure(err,'mock')
            self.assertIn(label,text)
            self.assertNotIn('private-secret',text)

    @patch('engine.client')
    def test_diagnostic(self,client):
        emit=Mock()
        api=client.return_value.__enter__.return_value
        e.check_key('mock',emit)
        api.models.list.assert_called_once_with()
        api.chat.completions.create.assert_not_called()
        api.audio.transcriptions.create.assert_not_called()
        self.assertIn('accessible',emit.call_args.args[1])

    def test_sdk_settings(self):
        sdk=MagicMock()
        with patch.dict('sys.modules',{'openai':sdk,'httpx':MagicMock()}):
            api=e.client('sk-proj-'+'a'*25)
            self.assertIsNone(api.organization)
            self.assertIsNone(api.project)
            self.assertEqual(sdk.OpenAI.call_args.kwargs['base_url'],'https://api.openai.com/v1')
