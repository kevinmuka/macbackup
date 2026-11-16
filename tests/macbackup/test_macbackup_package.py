"""The executable can load its internal package through the dotfile symlink."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[2]
CONFIG = REPO / 'home/.config'
SCRIPT = CONFIG / 'scripts/macbackup'


class PackageTests(unittest.TestCase):
    def test_only_the_command_is_in_scripts(self):
        self.assertTrue((REPO / 'lib/macbackup/locales/it.py').is_file())
        self.assertFalse((CONFIG / 'macbackup_lib').exists())
        self.assertFalse((CONFIG / 'scripts/macbackup_locale_it.py').exists())
        self.assertTrue(os.access(SCRIPT, os.X_OK))

    def test_symlinked_command_loads_both_languages(self):
        with tempfile.TemporaryDirectory() as directory:
            link = Path(directory) / 'macbackup'
            link.symlink_to(SCRIPT)
            for language, expected in (('en', 'protected file selection'),
                                       ('it', 'selezione protetta')):
                with self.subTest(language=language):
                    result = subprocess.run([sys.executable, str(link), '--help'], cwd=directory,
                                            env={**os.environ, 'MACBACKUP_LANG': language},
                                            capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(expected, result.stdout)
