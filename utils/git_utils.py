def extract_hostname_from_ssh(url: str) -> str:
    try:
        after_at = url.split("@", 1)[1]
        hostname = after_at.split(":", 1)[0]
        return hostname
    except Exception:
        return None