from __future__ import annotations

import argparse
import getpass
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class CommandResult:
    command: list[str]
    returncode: int
    stdout: str
    stderr: str


def run_command(command: list[str], *, input_text: str | None = None) -> CommandResult:
    completed = subprocess.run(
        command,
        input=input_text,
        text=True,
        capture_output=True,
        check=False,
    )
    return CommandResult(
        command=command,
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )


def require_gh() -> None:
    if shutil.which("gh") is None:
        raise SystemExit("GitHub CLI `gh` was not found on PATH.")


def read_token(env_var: str) -> str:
    token = os.getenv(env_var) or os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
    if token:
        return token.strip()
    token = getpass.getpass("GitHub token: ").strip()
    if not token:
        raise SystemExit("No token provided.")
    return token


def logout_existing(hostname: str, user: str | None) -> None:
    command = ["gh", "auth", "logout", "--hostname", hostname]
    if user:
        command.extend(["--user", user])
    result = run_command(command)
    if result.returncode != 0:
        print("No existing gh session was removed, or gh asked for interactive selection.")
        if result.stderr.strip():
            print(result.stderr.strip())


def login_with_token(hostname: str, git_protocol: str, token: str) -> None:
    command = [
        "gh",
        "auth",
        "login",
        "--hostname",
        hostname,
        "--git-protocol",
        git_protocol,
        "--with-token",
    ]
    result = run_command(command, input_text=token + "\n")
    if result.returncode != 0:
        raise SystemExit(
            "gh auth login failed.\n"
            "Check that the token is valid, unexpired, authorized for this org/repo, "
            "and has the scopes needed by GitHub CLI.\n\n"
            f"{result.stderr.strip()}"
        )


def setup_git(hostname: str) -> None:
    result = run_command(["gh", "auth", "setup-git", "--hostname", hostname])
    if result.returncode != 0:
        raise SystemExit(f"gh auth setup-git failed:\n{result.stderr.strip()}")


def verify(hostname: str) -> None:
    status = run_command(["gh", "auth", "status", "--hostname", hostname])
    print(status.stdout.strip() or status.stderr.strip())
    if status.returncode != 0:
        raise SystemExit("gh auth status still reports a problem.")

    api = run_command(["gh", "api", "user", "--jq", ".login"])
    if api.returncode != 0:
        raise SystemExit(f"gh api user failed:\n{api.stderr.strip()}")
    print(f"Authenticated GitHub user: {api.stdout.strip()}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Authenticate GitHub CLI from a token without browser/device-code login."
    )
    parser.add_argument("--hostname", default="github.com")
    parser.add_argument("--git-protocol", choices=["https", "ssh"], default="https")
    parser.add_argument(
        "--token-env",
        default="GITHUB_TOKEN",
        help="Environment variable to read first. GH_TOKEN and GITHUB_TOKEN are fallbacks.",
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Log out an existing gh account for this hostname before logging in.",
    )
    parser.add_argument(
        "--user",
        help="Existing gh username to remove when --replace is set, e.g. yasiralam14.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    require_gh()
    if args.replace:
        logout_existing(args.hostname, args.user)
    token = read_token(args.token_env)
    login_with_token(args.hostname, args.git_protocol, token)
    setup_git(args.hostname)
    verify(args.hostname)
    print("GitHub CLI and git credential helper are configured.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("\nAborted.")
