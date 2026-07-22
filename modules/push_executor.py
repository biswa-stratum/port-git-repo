import subprocess
import os
import shutil
import tempfile

class MigrationResult:
    def __init__(self, source_url, destination_url, success, error_message=""):
        self.source_url = source_url
        self.destination_url = destination_url
        self.success = success
        self.error_message = error_message

class PushExecutor:
    def __init__(self, provider):
        self.provider = provider

    def force_overwrite_migration(self, source_url: str, source_branch: str, destination_url: str) -> MigrationResult:
        temp_dir = tempfile.mkdtemp(prefix="git_migrate_")
        try:
            if not self.provider.repo_exists(destination_url):
                return MigrationResult(source_url, destination_url, False, "Destination repository does not exist (SSH check failed).")

            print(f"Cloning source branch {source_branch} from {source_url}...")
            subprocess.run(
                ["git", "clone", "--branch", source_branch, "--single-branch", source_url, temp_dir],
                check=True,
                capture_output=True,
                text=True
            )

            subprocess.run(["git", "remote", "add", "destination", destination_url], cwd=temp_dir, check=True)

            print(f"Pushing {source_branch} to destination {destination_url}...")
            result = subprocess.run(
                ["git", "push", "--force", "destination", f"{source_branch}:{source_branch}"],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )

            if result.returncode != 0:
                return MigrationResult(source_url, destination_url, False, f"Push failed: {result.stderr.strip()}")

            return MigrationResult(source_url, destination_url, True)

        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.strip() if e.stderr else e.stdout.strip()
            return MigrationResult(source_url, destination_url, False, f"Git command failed: {error_msg}")
        except Exception as e:
            return MigrationResult(source_url, destination_url, False, str(e))
        finally:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
