from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import bootstrap


class SetupTests(TestCase):
    @mock.patch('bootstrap.subprocess.run')
    @mock.patch('bootstrap.shutil.which',return_value='uv')
    def test_newer_python(self, which, run):
        with TemporaryDirectory() as tmp, mock.patch('bootstrap.sys.version','3.15.3'):
            marker = Path(tmp)/'installed.txt'
            marker.touch()
            bootstrap.provision(tmp)
            self.assertFalse(marker.exists())
            cmd = run.call_args_list[0].args[0]
            self.assertEqual(cmd[cmd.index('--python')+1],'3.13')
            self.assertIn('--managed-python',cmd)
            self.assertIn('tkinter',run.call_args_list[-1].args[0][-1])

    @mock.patch('bootstrap.shutil.which',return_value=None)
    def test_temp_uv(self, which):
        def simulate(args,check):
            if '--target' in args:
                folder = Path(args[args.index('--target')+1])/'bin'
                folder.mkdir()
                (folder/('uv.exe' if bootstrap.os.name=='nt' else 'uv')).touch()
        with TemporaryDirectory() as tmp, mock.patch('bootstrap.subprocess.run',side_effect=simulate) as run:
            bootstrap.provision(tmp)
            self.assertEqual(run.call_count,3)
            self.assertFalse(Path(run.call_args_list[1].args[0][0]).exists())
