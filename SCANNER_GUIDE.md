# Scanner guide

HOL scans the GitHub projects on this list with [`blood-scanner`](https://github.com/hashgraph-online/blood-scanner). This page explains how to read a result, repeat it on your computer and run the same scan on your own pull requests. The scanner reads files. It never runs the project.

## Read the result

A result has four parts:

- **Gate**, the short answer:

  | Gate | Meaning |
  | --- | --- |
  | `clear` | No high or critical finding, and nothing that matters was skipped |
  | `review` | At least one high finding, or native code next to a compiled file. The score cannot be above 69 |
  | `blocked` | A critical finding, or a required rule failed. The score is 0 |
  | `unknown` | Part of the project could not be checked. There is no score |

- **Score**, from 0 to 100, with a grade: A from 90, B from 80, C from 70, D from 60, F below 60. A scan of a folder cannot see your release history, so 90 is the highest score today.
- **Findings**, each with a rule, a severity, a file and usually a line. A rule costs its points once, however many findings it has. Findings in test code cost nothing.
- **Powers**: what each package can reach, such as files, the network or other programs.

The score adds up six parts: security behaviour (30), package conformance (20), dependencies (15), powers and native code (15), maintenance (10) and transparency (10). [The rules](https://github.com/hashgraph-online/blood-scanner/blob/main/docs/rules.md) list what each check looks for, what it costs and how to fix it.

A listing needs a complete scan. It does not need a certain score.

## Run it on your computer

Get the program for your system from the scanner's [install section](https://github.com/hashgraph-online/blood-scanner#install), which always names the newest version and shows how to check the download. Then:

```bash
./blood-scanner scan ./your-project
```

That is the scan the list runs, with the same rules and no limits set. The comment on a pull request names the version it used, so use the same version to get the same result.

More commands:

```bash
./blood-scanner lint ./your-project
./blood-scanner lint --explain TESTS_MISSING
./blood-scanner verify ./your-project
```

`lint` prints one line per finding, `lint --explain` shows one rule with an example, and `verify` runs only the package and dependency checks.

## Scan your own pull requests

1. Copy the [workflow template](https://github.com/hashgraph-online/blood-scanner/blob/main/docs/templates/blood-scan.yml) to `.github/workflows/blood-scan.yml` in your repository.
2. Change `branches: [main]` if your default branch has another name, and `plugin_dir: .` if your package is in a subfolder.
3. Commit the file and open the workflow run. Its summary page shows the report.

The template names the newest scanner by its full commit. It needs no secret and can only read the repository. It fails on a high or critical finding, or when the scan is not complete. [More about the settings](https://github.com/hashgraph-online/blood-scanner/blob/main/docs/add-to-your-project.md).

The workflow is optional for a listing. It does not change the score HOL shows, which comes from the nightly scan.

## Common fixes

| Rule | What to do |
| --- | --- |
| `TESTS_MISSING` | Add `test "..." { }` blocks for the behaviour users rely on |
| `TOOLCHAIN_UNPINNED` | Set `toolchain` in the root `package.blood` or `workspace.blood` |
| `LOCKFILE_MISSING` | Run `blood pkg lock` and commit `package.lock` |
| `BLOOD_STORE_NOT_IGNORED` | Add `.blood/` to `.gitignore`. `./blood-scanner lint --fix` does it for you |
| `DEP_UNPINNED`, `DEP_BRANCH_PIN` | Set `tag` or `rev` for the dependency |
| `GITHUB_ACTION_UNPINNED` | Name the action by its full commit, with the version in a comment |
| `WRITE_ALL_PERMISSIONS` | List only the permissions each job needs |
| `README_MISSING`, `LICENSE_MISSING`, `SECURITY_MD_MISSING` | Add the file at the top of the repository |
| `HARDCODED_SECRET` | Revoke the credential first, then remove it from the code |

The next nightly scan picks up what you push to your default branch.

## When a finding is wrong

[Report it](https://github.com/hashgraph-online/blood-scanner/issues/new?template=wrong-finding.yml). Wrong findings are fixed in the rules, so every project gains from the report.

If the finding is right and you accept it, list it in a [baseline file](https://github.com/hashgraph-online/blood-scanner#accepting-a-finding). Your own workflow then passes. The finding still counts in the score.
