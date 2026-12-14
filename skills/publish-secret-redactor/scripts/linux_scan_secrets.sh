#!/usr/bin/env bash
# Publish Secret Redactor – Linux Mint / Hermes Edition (linux_scan_secrets.sh)
# Skanner filer, mapper eller staged Git-filer for API-nøkler, passord, tokens,
# private nøkler og sensitive konfigurasjonsfiler før publisering til GitHub eller internett.
#
# Bruk:
#   ./linux_scan_secrets.sh --path <fil-eller-mappe> [--git-staged] [--redact]
#
# Exit codes:
#   0 = Rent (ingen hemmeligheter eller sensitive filer funnet)
#   1 = Funn (publisering MÅ stoppes til funnene er sensurert/ekskludert)
#   2 = Ugyldig sti eller kjørefeil

set -euo pipefail

exec python3 - "$@" <<'PYEOF'
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

IGNORED_DIRS = {
    ".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache",
    "dist", "build", "bin", "obj", ".next", ".nuxt", ".cache",
}

BINARY_EXTENSIONS = {
    ".exe", ".dll", ".so", ".dylib", ".bin", ".pdb", ".lib", ".obj",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico", ".tiff", ".psd",
    ".mp4", ".mov", ".mkv", ".avi", ".webm", ".mp3", ".wav", ".ogg", ".flac", ".m4a",
    ".zip", ".7z", ".rar", ".tar", ".gz", ".bz2", ".xz",
    ".pdf", ".woff", ".woff2", ".ttf", ".otf", ".eot", ".sqlite", ".db",
    ".pyc", ".pth", ".safetensors", ".onnx",
}

BLOCKED_FILE_PATTERNS = [
    re.compile(r"^\.env($|\.(?!example$|sample$|template$|dist$).+)", re.IGNORECASE),
    re.compile(r"^github-config\.json$", re.IGNORECASE),
    re.compile(r"^credentials\.json$", re.IGNORECASE),
    re.compile(r"^secrets\.(json|ya?ml|toml|ini|txt)$", re.IGNORECASE),
    re.compile(r"^service[-_]?account.*\.json$", re.IGNORECASE),
    re.compile(r"^id_(rsa|dsa|ecdsa|ed25519)$", re.IGNORECASE),
    re.compile(r"\.(pem|key|p12|pfx|jks|keystore)$", re.IGNORECASE),
    re.compile(r"^\.netrc$", re.IGNORECASE),
    re.compile(r"^\.pypirc$", re.IGNORECASE),
]

PLACEHOLDER_RE = re.compile(
    r"^(<[^>]+>|\$\{?[A-Z0-9_]+\}?|YOUR_[A-Z0-9_]+|DIN_[A-Z0-9_]+|PLACEHOLDER|"
    r"EXAMPLE|CHANGEME|REPLACE_ME|SENSURERT|REDACTED|DUMMY|TEST_ONLY|xxxx+|\*+|\.\.\.)$",
    re.IGNORECASE,
)

RULES = [
    (
        "Privat nøkkel (PEM/SSH/PGP)",
        re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----"),
        "<SENSURERT_PRIVAT_NOKKEL>",
        0,
    ),
    (
        "OpenAI API-nøkkel",
        re.compile(r"\bsk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_\-]{20,}\b"),
        "<SENSURERT_OPENAI_API_NOKKEL>",
        0,
    ),
    (
        "Anthropic API-nøkkel",
        re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}\b"),
        "<SENSURERT_ANTHROPIC_API_NOKKEL>",
        0,
    ),
    (
        "Google / Gemini API-nøkkel",
        re.compile(r"\bAIza[0-9A-Za-z_\-]{30,45}\b"),
        "<SENSURERT_GOOGLE_API_NOKKEL>",
        0,
    ),
    (
        "GitHub Token",
        re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
        "<SENSURERT_GITHUB_TOKEN>",
        0,
    ),
    (
        "AWS Access Key ID",
        re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
        "<SENSURERT_AWS_ACCESS_KEY>",
        0,
    ),
    (
        "HuggingFace Token",
        re.compile(r"\bhf_[A-Za-z0-9]{20,}\b"),
        "<SENSURERT_HF_TOKEN>",
        0,
    ),
    (
        "Stripe Live/Restricted Key",
        re.compile(r"\b(?:sk|rk)_live_[0-9A-Za-z]{16,}\b"),
        "<SENSURERT_STRIPE_NOKKEL>",
        0,
    ),
    (
        "Slack Token",
        re.compile(r"\bxox[baprs]-[0-9A-Za-z\-]{10,}\b"),
        "<SENSURERT_SLACK_TOKEN>",
        0,
    ),
    (
        "Discord Webhook URL",
        re.compile(r"https://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/webhooks/[0-9]+/[A-Za-z0-9_\-]+"),
        "<SENSURERT_DISCORD_WEBHOOK>",
        0,
    ),
    (
        "Telegram Bot Token",
        re.compile(r"\b[0-9]{8,10}:[A-Za-z0-9_\-]{35}\b"),
        "<SENSURERT_TELEGRAM_TOKEN>",
        0,
    ),
    (
        "JWT Token",
        re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b"),
        "<SENSURERT_JWT_TOKEN>",
        0,
    ),
    (
        "Authorization Header (Bearer/Basic)",
        re.compile(r"(Authorization\s*[:=]\s*[\"']?(?:Bearer|Basic)\s+)([A-Za-z0-9_\-\.=+/]{12,})", re.IGNORECASE),
        r"\1<SENSURERT_AUTH_TOKEN>",
        2,
    ),
    (
        "URL med innloggingsdetaljer (user:pass@host)",
        re.compile(
            r"\b((?:https?|ftps?|postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|amqp|smtp)://[^/\s:@\"']+:)([^/\s@\"']{4,})(@)",
            re.IGNORECASE,
        ),
        r"\1<SENSURERT_PASSORD>\3",
        2,
    ),
    (
        "Hardkodet passord / hemmelighet / API-nøkkel",
        re.compile(
            r"((?:api[_-]?key|apikey|access[_-]?token|refresh[_-]?token|auth[_-]?token|client[_-]?secret|"
            r"private[_-]?key|secret[_-]?key|aws[_-]?secret[_-]?access[_-]?key|password|passwd|pwd|"
            r"passord|hemlighet|hemmelighet|_authToken)\s*[\"']?\s*[:=]\s*[\"'])([^\"']{6,})([\"'])",
            re.IGNORECASE,
        ),
        r"\1<SENSURERT_HEMMELIGHET>\3",
        2,
    ),
    (
        "Hardkodet nøkkel/passord (uten anførselstegn, f.eks. .env/ini)",
        re.compile(
            r"^(\s*(?:export\s+)?(?:[A-Z0-9_]*(?:API_KEY|SECRET|TOKEN|PASSWORD|PASSWD|PWD|PASSORD|PRIVATE_KEY)[A-Z0-9_]*)\s*=\s*)([^\s#\"']{8,})",
            re.IGNORECASE,
        ),
        r"\1<SENSURERT_HEMMELIGHET>",
        2,
    ),
]


def mask_secret(val: str) -> str:
    if not val or len(val) <= 8:
        return "****"
    return val[:4] + "...****"


def is_placeholder(val: str) -> bool:
    if not val or not val.strip():
        return True
    t = val.strip()
    if PLACEHOLDER_RE.match(t):
        return True
    if "SENSURERT" in t.upper() or "REDACTED" in t.upper():
        return True
    return False


def collect_files(root: Path, git_staged: bool) -> list[Path]:
    if git_staged:
        res = subprocess.run(
            ["git", "-C", str(root), "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            print(f"FEIL: Klarte ikke å lese staged Git-filer fra '{root}': {res.stderr.strip()}", file=sys.stderr)
            sys.exit(2)
        out = []
        for rel in res.stdout.splitlines():
            rel = rel.strip()
            if rel:
                p = root / rel
                if p.is_file():
                    out.append(p)
        return out

    if root.is_file():
        return [root]

    result = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]
        for fname in filenames:
            result.append(Path(dirpath) / fname)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish Secret Redactor (Linux / Hermes)")
    parser.add_argument("-p", "--path", default=".", help="Fil eller mappe som skal skannes")
    parser.add_argument("--git-staged", action="store_true", help="Skann kun staged filer i Git-repoet")
    parser.add_argument("--redact", action="store_true", help="Erstatt funn i tekstfiler med <SENSURERT_...>-plassholdere")
    args = parser.parse_args()

    target = Path(args.path).expanduser().resolve()
    if not target.exists():
        print(f"FEIL: Finner ikke stien: {target}", file=sys.stderr)
        return 2

    files = collect_files(target, args.git_staged)
    findings = []
    redacted_files = []

    for fpath in files:
        fname = fpath.name
        ext = fpath.suffix.lower()

        for bp in BLOCKED_FILE_PATTERNS:
            if bp.search(fname):
                findings.append((str(fpath), 0, "Sensitiv fil (bør ekskluderes/.gitignore)", fname))
                break

        if ext in BINARY_EXTENSIONS:
            continue
        try:
            if fpath.stat().st_size > 5 * 1024 * 1024:
                continue
            text = fpath.read_text(encoding="utf-8")
        except Exception:
            continue

        lines = text.splitlines(keepends=True)
        new_lines = []
        modified = False

        for idx, line in enumerate(lines, start=1):
            updated = line
            for name, regex, repl, group_idx in RULES:
                for m in regex.finditer(updated):
                    matched_val = m.group(group_idx) if group_idx > 0 else m.group(0)
                    if is_placeholder(matched_val):
                        continue
                    findings.append((str(fpath), idx, name, mask_secret(matched_val)))

                if args.redact:
                    def _sub(match, _repl=repl, _gidx=group_idx):
                        val = match.group(_gidx) if _gidx > 0 else match.group(0)
                        if is_placeholder(val):
                            return match.group(0)
                        return match.expand(_repl)

                    candidate = regex.sub(_sub, updated)
                    if candidate != updated:
                        updated = candidate
                        modified = True

            new_lines.append(updated)

        if args.redact and modified:
            fpath.write_text("".join(new_lines), encoding="utf-8", newline="")
            redacted_files.append(str(fpath))

    print(f"Skannet {len(files)} fil(er) i: {target}")
    if not findings:
        print("OK: Ingen API-nøkler, passord eller sensitive filer funnet.")
        return 0

    print(f"ADVARSEL: Fant {len(findings)} mulig(e) hemmelighet(er) eller sensitiv(e) fil(er):")
    for fpath, line_no, cat, masked in findings:
        loc = f"{fpath}:{line_no}" if line_no > 0 else fpath
        print(f"  - [{cat}] {loc}  (maskert: {masked})")

    if args.redact and redacted_files:
        print(f"Sensurerte {len(redacted_files)} fil(er) med plassholdere. Kjør skanneren på nytt uten --redact for å bekrefte 0 funn.")

    return 1


if __name__ == "__main__":
    sys.exit(main())
PYEOF
