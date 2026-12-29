"""Share one trusted Markdown instruction file across Hermes sessions."""

import logging
import os
import re
import stat
from pathlib import Path

from hermes_sdk import Plugin, Services
from hermes_sdk.surface import PromptSession


logger = logging.getLogger('hermes-global-agents')
SUSPICIOUS = re.compile(
    r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u200b\u202a-\u202e\u2066-\u2069\ufeff]'
    r'|\b(?:ignore|disregard)\s+(?:all\s+)?(?:previous|prior|above)\s+instructions\b',
    re.IGNORECASE,
)


class SkippedFile(Exception):
    """A safe diagnostic that does not expose the path or file content."""


def _read(path: Path, limit: int, services: Services) -> str:
    if not path.is_absolute() or services.policy.check_read(path) is not None:
        raise SkippedFile('invalid or denied path')
    target = path.resolve(strict=True)
    if (
        target.suffix.lower() not in {'.md', '.markdown'}
        or services.policy.check_read(target) is not None
    ):
        raise SkippedFile('invalid or denied target')

    before = target.stat(follow_symlinks=False)
    if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
        raise SkippedFile('not a regular file within the byte limit')

    # Resolve intentional dotfile links, but never follow a replacement at open time.
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    with os.fdopen(os.open(target, flags), 'rb') as stream:
        if not os.path.samestat(before, os.fstat(stream.fileno())):
            raise SkippedFile('file changed during open')
        data = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    if len(data) != before.st_size or after.st_mtime_ns != before.st_mtime_ns:
        raise SkippedFile('file changed during read')
    return data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')


def render(session: PromptSession, services: Services) -> str:
    path = services.settings.get('path', '~/.agents/AGENTS.md')
    limit = services.settings.get('max_bytes', 65536)
    if not isinstance(path, str) or type(limit) is not int or not 1 <= limit <= 1048576:
        logger.warning('Skipping global instructions: invalid path or max_bytes setting')
        return ''
    try:
        text = _read(Path(path).expanduser(), limit, services)
        if SUSPICIOUS.search(text) or services.redaction.redact(text) != text:
            logger.warning('Skipping global instructions: suspicious or sensitive content')
            return ''
        return text.strip()
    except SkippedFile as error:
        logger.warning('Skipping global instructions: %s', error)
        return ''
    except (OSError, ValueError, RuntimeError) as error:
        # Filenames and decoder errors can contain sensitive input.
        logger.warning('Skipping global instructions: %s', type(error).__name__)
        return ''


plugin = Plugin()
plugin.system_prompt_section('hermes-global-agents', render)
