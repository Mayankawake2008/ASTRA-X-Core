# Local development automation (1.1.0)

Run from the repository root using the project's activated virtual environment.

## Verify the repository

```console
python -m automation.controller execute verification_001.json --approve
```

The committed verification fixture is used when there is no local instruction
with that name. Tests, lint, formatting, analytical benchmarks and coverage
measurement run automatically. The local automation controller measures coverage but does not enforce the 95% threshold. GitHub CI separately enforces a minimum 95% scientific package coverage threshold.

## Apply a reviewed change instruction

Save a locally trusted JSON instruction in `automation/instructions/`. Example:

```json
{
  "task_id": "example_001",
  "description": "Add a note about educational scientific computation",
  "operations": [
    {
      "action": "create_file",
      "path": "docs/example_note.md",
      "content": "# Educational use\n\nNot flight-certified.\n"
    }
  ]
}
```

Preview:
```console
python -m automation.controller preview example_001.json
```

Read the diff and copy the complete approval_digest. Approve only if the
content is what you intended.

```console
python -m automation.controller execute example_001.json --approve --digest YOUR_DIGEST
```

The digest binds the instruction, the proposed file bytes and the existing
file bytes. Stale approval is rejected. A backup is created and verified,
approved edits are applied, and all five verification commands run, regardless
of the commands named in a change instruction. Failed checks trigger rollback
of updates and removal of files created by that transaction only when their
bytes still match. Independently modified files are left for manual review.
A JSON report and backups are local, ignored by Git.

## Limits

This is controlled orchestration, **not an operating-system sandbox**. Python
source and tests can act with your account permissions (including network,
filesystem and subprocess access). Never approve untrusted code or an
instruction you have not reviewed. The allowlist is for controller file
operations, not for Python executed by verification. Do not edit files or
run multiple development tools concurrently during a transaction. Hard process
termination or power loss can leave a lock and partially applied changes;
review the backups and Git diff before manually removing a stale lock.
New-file atomic installation uses hard links on the local filesystem
(NTFS and typical Linux filesystems support this). No automatic commits,
pushes, releases, or package installation are performed. Existing user files
are never deleted by an instruction; rollback may remove only its own new
files. The local controller's 95% coverage value is a configuration target. GitHub CI separately enforces its 95% minimum.
