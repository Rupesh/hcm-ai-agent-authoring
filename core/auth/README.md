# Local connection settings

The folders below hold local non-secret environment settings, isolated from both read-only upstream packages:

```text
core/auth/
  fscr/fusionEnv.properties
  aistudio/env.properties
```

The actual settings files are ignored by Git and excluded from Git archives. Passwords, client secrets, access/refresh tokens, and encrypted credential stores remain in the packages' approved external private storage, never here. Repository exclusions are not a substitute for filesystem access controls.

## Active configuration

The files here are the active master connection settings. FSCR reads its master through `--properties`. [The AI Studio launcher](../../integrations/aistudio/run.py) validates its master and prepares the CLI-required `env.properties` in the selected Studio build root. The CLI continues to run from that build root; credentials stay in its approved external store.

Edit master settings only, then request validation in Codex. The launcher propagates master changes only when its workspace copy is absent, already identical, or unchanged since the last managed preparation. A conflicting workspace edit stops the invocation for reconciliation. It never overwrites package files or implements OAuth itself.

Previous working copies and the pre-migration local registry have been retained for rollback. See [the configuration user manual](../../docs/configuration-user-manual.md) for setup, validation, change handling, and recovery. Sanitized starter files are [FSCR](fscr/fusionEnv.properties.example) and [AI Studio](aistudio/env.properties.example); replace their placeholders with approved non-secret values before use.
