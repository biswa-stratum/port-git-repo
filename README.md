# Git Repository Migration Tool

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## Description

This tool automates Git branch migration between repositories. It reads a CSV file specifying source repos, branches, and destination repos, then clones each source branch and force-pushes it to the corresponding destination. Designed for bulk multi-repo migrations across Bitbucket organizations.

## Features

- 🔄 Automated batch migration from CSV
- 📦 Single-branch clone + force-push workflow
- 📊 Real-time progress bar + summary report
- ⚡ Built-in Bitbucket provider with repo/branch validation

## Prerequisites

- Python 3.10+ (managed via conda `environment.yml`)
- Git installed with SSH keys configured for both source and destination hosts
- `colorama` package installed

## Setup

```bash
# Create conda environment
conda env create -f environment.yml
conda activate port-git-repo

# Or pip-based setup
pip install colorama
```

## Usage

### CSV Format

```csv
source_ssh_url,branch_name,destination_ssh_url
```

No header row. Each line represents one migration task.

### Example CSV (from `repos.csv`)

```csv
git@bitbucket.org:fsstech/blaze-cache-manager.git,development,git@bitbucket.org:fss-delivery-organization/blaze-cache-manager.git
git@bitbucket.org:fsstech/blaze-backend-code-gen.git,development,git@bitbucket.org:fss-delivery-organization/blaze-backend-code-gen.git
```

### Running the Migration

```bash
export PYTHONPATH=$PYTHONPATH:.
python scripts/run_migration.py <path_to_csv>
```

### Example

```bash
export PYTHONPATH=$PYTHONPATH:.
python scripts/run_migration.py repos.csv
```

### Verifying Migration

```bash
bash tests/verify_migration/verify_migration.sh
```

## How It Works

1. **Read CSV** — parses `source_url, branch, destination_url` from each row.
2. **Validate** — checks that the destination repo exists via `BitbucketProvider.repo_exists()`.
3. **Clone** — clones the source branch to a temp directory (`PushExecutor.force_overwrite_migration`).
4. **Push** — adds `destination` remote and runs `git push --force`.
5. **Cleanup** — removes the temp directory.
6. **Summary** — prints success/failure counts and error details.

## Project Structure

```text
├── scripts/
│   └── run_migration.py      # Main entry point (MigrationRunner)
├── providers/
│   ├── base_provider.py      # Abstract provider interface
│   └── bitbucket_provider.py # Bitbucket-specific git ls-remote logic
├── modules/
│   └── push_executor.py      # PushExecutor: clone → push → cleanup
├── utils/
│   └── git_utils.py          # extract_hostname_from_ssh()
├── tests/
│   └── verify_migration/
│       └── verify_migration.sh  # Post-migration verification script
├── repos.csv                   # Sample migration tasks (27 repos)
├── environment.yml             # Conda environment (Python 3.10 + colorama, tqdm)
└── .vscode/settings.json       # VS Code settings
```

## Configuration

- SSH keys must grant read access to source repos and write access to destination repos.
- `PYTHONPATH` must include the project root for module imports.
- CSV delimiter is comma (`,`); no header row.

## Contributing

1. Fork the repository.
2. Create a feature branch (`feat/<name>` or `fix/<name>`).
3. Make changes and test with `python scripts/run_migration.py <test_csv>`.
4. Open a Pull Request with a description of your changes.
5. Follow Python conventions: PEP 8, type hints, descriptive variable names.

## License

MIT — see [LICENSE](LICENSE).
