from providers.base_provider import BaseProvider
import subprocess

class BitbucketProvider(BaseProvider):
    def _run_git_ls_remote(self, repo_url: str, args: list = None) -> str:
        command = ["git", "ls-remote", repo_url]
        if args:
            command.extend(args)
        
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            return ""

    def repo_exists(self, repo_url: str) -> bool:
        # If ls-remote returns any output, the repo exists
        output = self._run_git_ls_remote(repo_url)
        return len(output) > 0

    def branch_exists(self, repo_url: str, branch: str) -> bool:
        output = self._run_git_ls_remote(repo_url, ["--heads", branch])
        return len(output) > 0

    def get_default_branch(self, repo_url: str) -> str:
        # Look for HEAD symref
        output = self._run_git_ls_remote(repo_url, ["--symref", "HEAD"])
        if output:
            # output format: "ref: refs/heads/master HEAD"
            try:
                parts = output.split()
                ref_path = parts[1]
                return ref_path.split("/")[-1]
            except (IndexError, ValueError):
                pass
        return "master"

    def get_clone_url(self, repo_url: str) -> str:
        return repo_url
