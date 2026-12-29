# Hermes Global Agents

Keep your personal coding rules in one `AGENTS.md` and use them across projects in [Hermes Agent](https://hermesagent.com/). The plugin reads a local Markdown file when a new session starts. It leaves `SOUL.md`, repository instructions and your working tree alone.

For example, put your commit policy in your dotfiles and keep each project's build commands in its own `AGENTS.md`. Hermes receives both. The plugin adds a separate prompt section; it does not define precedence or enforce rules at the tool level.

## Install

Requires Hermes Agent **1.1.2 or newer**. No additional Python packages are required. Tested on Linux.

1. Create or review `~/.agents/AGENTS.md` on the machine running Hermes. A symlink to your own dotfiles is fine.
2. Install the plugin in the profile that should use it:

   ```sh
   hermes plugins install dougmaitelli/hermes-global-agents --enable
   ```

3. Start a **new session**. If the CLI asks you to restart a running gateway, do so first. Resuming an existing chat keeps its original instructions.

### Use a different file

Point Hermes at your existing checkout instead of copying or linking a file:

```sh
hermes config set plugins.entries.hermes-global-agents.settings.path "$HOME/dotfiles/agents/AGENTS.md"
```

Pull and review changes to your dotfiles yourself. The next new session reads the updated file. There is no background sync.

| Setting | Default | Behavior |
| --- | --- | --- |
| `path` | `~/.agents/AGENTS.md` | Absolute path or a path starting with `~/`. The resolved target must be a regular `.md` or `.markdown` file encoded as UTF-8. |
| `max_bytes` | `65536` | Integer from 1 to 1048576. Files over the limit are skipped, not truncated. Hermes also applies its own prompt budget. |

Use `hermes plugins config hermes-global-agents` to inspect or change both settings. For example, to limit the file to 16 KiB:

```sh
hermes config set plugins.entries.hermes-global-agents.settings.max_bytes 16384
```

## Trust and privacy

**Only use a file you trust.** Its contents become part of the system prompt, which Hermes can store with the session and send to your model provider. Anyone who can change the file, its symlink or its parent directories can influence future sessions. Do not put credentials in it. Avoid pointing at a shared writable directory or an unreviewed checkout.

The plugin checks Hermes read policy on the configured path and resolved target. It skips files flagged by Hermes secret redaction, selected control characters or a narrow check for instructions to ignore prior rules. These checks can miss unsafe text or reject benign examples. They are not a sandbox or a substitute for review.

The plugin reads the configured file outside its own data directory. It makes no network or model calls of its own, writes no files, runs no commands, collects no telemetry and adds no tools. It does not install other dotfiles.

## Troubleshooting

Run `hermes plugins show hermes-global-agents` to check that the plugin is enabled. Missing, empty, invalid or rejected files leave the session usable without global rules. Look for `Skipping global instructions` in the Hermes logs. Check the resolved file, permissions, encoding and byte limit. Empty files are silent. If you already load the same instructions another way, disable one source to avoid duplicates.

To disable for future sessions:

```sh
hermes plugins disable hermes-global-agents
```

## Development

From the repository root, use a Python 3.14 environment with Hermes Agent and Ruff installed. CI pins the tested versions in [the workflow](.github/workflows/ci.yml).

```sh
ruff check .
ruff format --check .
python -m unittest discover -s tests -v
hermes plugins manifest --check .
hermes plugins doctor --ci .
hermes plugins validate . --require-sdk --install-deps
```

Licensed under the [MIT License](LICENSE).
