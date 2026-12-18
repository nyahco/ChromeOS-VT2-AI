"""Exercise key management and normal startup with temporary fake credentials."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import study

with TemporaryDirectory() as home, patch.dict(os.environ, {'HOME':home, 'GEMINI_API_KEY':''}):
    path = Path.home()/'.local/state/chromeos-vt2-ai/gemini.key'
    assert not study.read_saved(path)
    with patch('sys.argv',['study','--save-key']), patch.object(study,'check_key',return_value=''):
        for value in ('first-test-key','replacement-test-key'):
            with patch.object(study,'prompt_key',return_value=value):
                study.run()
            assert study.read_saved(path)==value
            assert path.stat().st_mode & 0o777 == 0o600
    with patch('sys.argv',['study']), patch('sys.stdin.isatty',return_value=True), patch.object(
            study,'check_key',return_value='') as validate, patch.object(study,'prompt_key') as ask, patch(
            'builtins.input',return_value='CANCEL'):
        try:
            study.run()
        except SystemExit as e:
            assert str(e)=='Cancelled.'
        validate.assert_called_once_with('replacement-test-key')
        ask.assert_not_called()
    path.chmod(0o644)
    try:
        study.read_saved(path)
    except SystemExit:
        pass
    else:
        raise AssertionError('Unsafe key permissions accepted')
    with patch('sys.argv',['study','--forget-key']):
        study.run()
    assert not path.exists()
print('PASS: save, replace, permissions, reuse, cancel, forget')
