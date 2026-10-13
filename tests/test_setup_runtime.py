import hashlib
import importlib.util
import json
import pathlib
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('setup_runtime', pathlib.Path(__file__).resolve().parents[1] / 'engine/setup_runtime.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name) / 'extension'
        self.support = pathlib.Path(self.temp.name) / 'support'
        (self.root / 'runtime').mkdir(parents=True)
        self.asset = self.root / 'runtime/example.whl'
        self.asset.write_bytes(b'wheel fixture')
        self.manifest = self.root / 'runtime/assets.json'
        self.manifest.write_text(json.dumps({'sha256': {'runtime/example.whl': hashlib.sha256(self.asset.read_bytes()).hexdigest()}}))
        for target, value in [('sys.version_info', (3, 13)), ('platform.system', 'Darwin'), ('platform.machine', 'arm64')]:
            p = patch.object(setup.sys, 'version_info', value) if target.startswith('sys.') else patch.object(setup.platform, target.split('.')[1], return_value=value)
            p.start()
            self.addCleanup(p.stop)

    def test_tampered_asset_never_installs(self):
        self.asset.write_bytes(b'corrupt')
        with patch.object(setup.venv, 'EnvBuilder') as builder:
            with self.assertRaisesRegex(RuntimeError, '破損'):
                setup.prepare(self.root, self.support)
            builder.assert_not_called()

    def test_failed_install_never_marks_ready_and_can_retry(self):
        with patch.object(setup.venv, 'EnvBuilder'), patch.object(setup.subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'pip')):
            with self.assertRaises(subprocess.CalledProcessError):
                setup.prepare(self.root, self.support)
        self.assertFalse(list(self.support.rglob('ready.json')))
        # Lock must be released after failure; retry reaches the installer again.
        with patch.object(setup.venv, 'EnvBuilder'), patch.object(setup.subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'pip')) as run:
            with self.assertRaises(subprocess.CalledProcessError):
                setup.prepare(self.root, self.support)
            self.assertTrue(run.called)

    def test_wheel_install_is_offline(self):
        def create(environment):
            (environment / 'bin').mkdir(parents=True, exist_ok=True)
            (environment / 'bin/python3').touch()
        with patch.object(setup.venv, 'EnvBuilder') as builder, patch.object(setup.subprocess, 'run') as run:
            builder.return_value.create.side_effect = create
            result = setup.prepare(self.root, self.support)
            self.assertTrue(result['offline'])
            self.assertIn('--no-index', run.call_args_list[0].args[0])
            self.assertIn('--only-binary=:all:', run.call_args_list[0].args[0])
            self.assertEqual(run.call_count, 3)
            run.reset_mock()
            setup.prepare(self.root, self.support)
            run.assert_not_called()


if __name__ == '__main__':
    unittest.main()
