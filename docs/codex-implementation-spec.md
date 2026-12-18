# Codex skills port — implementation specification

## Outcome

A maintainer ports an upstream change into the native Claude Code plugins once. The Codex build reuses that revision and reports exactly which compatibility decisions need another look. A user can install the supported skills into a separate project's `.agents/skills/` and invoke them in Codex. The repository tracks one canonical skill tree and small, reviewable Codex-specific changes. Installed copies are disposable build products.

## Source and deliverables

Keep the existing `cursor/plugins` → `plugins/pstack/` and `plugins/cursor-team-kit/` translation workflow documented in `docs/upstream-sync.md`. Use those local plugins as build inputs, including fork-specific GitLab support. Keep the Claude marketplace, session hook, plugin manifests and skill bodies usable independently of the Codex tooling.

Implement the following under `ports/codex/`:

- A versioned JSON compatibility manifest, file-scoped adaptation rules, a CLI, and automated tests.
- A concise guide covering installation, removal, supported skills, and how to review a sync. Generate the support list from the manifest. Link the guide from the root README.
- Deterministic local builds using the checked-out files. Ignore generated output in Git. Do not fetch upstream, install into a user's home, or modify a consuming project as a side effect of a build.

## Compatibility manifest

Use `<plugin>/<skill-directory>` as the stable source ID. Enumerate every `plugins/*/skills/*/SKILL.md` in this checkout (currently 59 pstack and 16 cursor-team-kit skills). Each ID has exactly one entry. Example structure, with an illustrative digest:

```json
{
  "schemaVersion": 1,
  "skills": {
    "pstack/principle-boundary-discipline": {
      "status": "passthrough",
      "name": "principle-boundary-discipline",
      "reviewedDigest": "<sha256>",
      "resources": [],
      "requires": []
    }
  }
}
```

| Field or status | Required behavior |
| --- | --- |
| `passthrough` | Install the entire skill directory byte-for-byte with the same filenames and executable bits. Preserve the existing frontmatter name and use it as the install directory name. A filename change, invocation rewrite, or bundled external file makes the skill adapted. |
| `adapted` | Start with the source directory. Apply a declared ordered list of rules and bundle declared resources. Preserve the original name by default. If two names collide, assign a stable explicit alias, adapt the frontmatter and referencing skills, and verify discovery. |
| `deferred` | Omit from installation. Require a specific reason and a condition for enabling the skill, such as verified transcript access or a supported worker lifecycle. |
| `resources` | Declare required files outside the skill tree by repo-relative path. For bundled files specify their destination within the installed skill. Include every external input used to generate instructions, even when it is only read at build time. |
| `requires` | List required skill IDs, including cross-plugin calls. Validate their existence and require every shipped dependency to ship. Track optional integrations separately in prose, with an explicit fallback. |
| `reviewedDigest` | Record the SHA-256 of the last reviewed source inputs. Cover the skill tree and declared external inputs. Include sorted repo-relative paths, content hashes, and executable bits in an unambiguous canonical encoding. Document the encoding and test it. Exclude timestamps, absolute checkout paths, and Git commit IDs. |

A clean compatibility check means the recorded revision was reviewed. A keyword scan alone cannot establish that a skill works in Codex. Include playbooks, references, and commands in that review. Keep rules together with the manifest in code review. Reject unknown statuses, duplicate IDs or install names, missing resources, path traversal and output collisions before publishing any files.

## Command contract

The executable name and implementation language are implementation choices. Provide these operations:

1. **Check.** Compare discovery, digests, and dependencies to the manifest. Report added, removed, and changed IDs, including shared-helper changes for every consumer. Treat renames as removal plus addition. Identify affected dependents for smoke testing. Exit nonzero on unresolved differences. Leave the manifest untouched.
2. **Accept a review.** Refresh digests only for IDs explicitly selected by the maintainer after reviewing the source diff. An unchanged portable workflow needs only this digest update. An adapted workflow may also need a rule edit. A normal build must never silently accept changed inputs.
3. **Build.** Require a clean check. Stage shipped skills in a fresh output tree, apply file-scoped rules, then validate before publishing. Each textual replacement must match its expected source passage exactly once. Report the skill, path, and rule on mismatch. Preserve assets and executable bits. Produce an inventory of installed names, source IDs, and output hashes. Rebuilding identical inputs must produce identical artifacts.
4. **Install or upgrade into an explicit project path.** Preflight all destination names. Keep a receipt of owned files and hashes outside the skill directories. Refuse to overwrite unrelated skills or locally modified files. Remove obsolete owned files on upgrade. Lock concurrent installs and stage or roll back updates so failure leaves the previous installation usable. A second install with the same inputs is a no-op.
5. **Uninstall.** Use the receipt to remove owned, unmodified files only. Report any local edits and preserve other skills, including files added by the user inside an installed directory.

## First release

Review all discovered entries. Ship confirmed portable skills directly. Deliver at least these two end-to-end cases:

- **Identical skill:** install `pstack/principle-boundary-discipline` under its existing name. Compare the source and installed trees, then invoke it from a fresh Codex session in a disposable project.
- **Adapted skill:** port `cursor-team-kit/get-pr-comments`. Bundle the existing plugin's `scripts/git-host.sh` and replace its `$CLAUDE_PLUGIN_ROOT` lookup with instructions that resolve the helper from the installed skill. Keep the working directory in the consumer repo for remote detection. Verify both GitHub and GitLab with fixture remotes and stubbed CLIs. Demonstrate that the installed skill works without access to the source checkout.

Start with explicit invocation. Audit skills that depend on Claude semantics individually. For `setup-pstack`, review `AskUserQuestion`, model defaults, and writes to Claude settings. For `poteto-mode` and `arena`, inspect worker briefs, delegation, isolation, and result collection. For `recall`, inspect transcript format and project scoping. For `no-prose`, verify typed-only invocation. Mark a skill deferred if essential behavior is unresolved. Document that automatic Claude session-hook behavior is outside the first Codex release.

## Acceptance and handoff

- Run the existing Claude checks: `bash tests/upstream-parity.sh`, `bash tests/upstream-sync.sh`, and `bash tests/session-hook.sh`. Keep their original expectations.
- Test discovery and digest changes with file addition, deletion, renaming, mode changes, nested reference edits and a shared-helper edit. Changing one unrelated skill must leave the other skills' review digests valid.
- Rehearse an upstream sync in a fixture. Change a portable paragraph, confirm only its digest needs accepting, and verify the new bytes reach the install. Change an adapted source passage, accept its reviewed digest, and verify the stale rule still fails until corrected.
- Test deterministic output, a missing dependency, an install-name collision, a retired skill, interrupted upgrades, reinstall, and uninstall with user edits. Assert that failed checks leave source, manifest, and the prior installation intact.
- Record the Codex client/version used for the two live smoke tests, exact commands, and observed results. Distinguish fixture coverage from live discovery and invocation in the implementation handoff.
