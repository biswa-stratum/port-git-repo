from abc import ABC

class BaseProvider(ABC):
    def repo_exists(self, repo_url: str) -> bool:
        # default: use git ls-remote
        pass

    def branch_exists(self, repo_url: str, branch: str) -> bool:
        # default: use git ls-remote --heads
        pass

    def get_default_branch(self, repo_url: str) -> str:
        pass

    def get_clone_url(self, repo_url: str) -> str:
        pass
