#!/usr/bin/env python3
"""Refresh the generated section of the Quantumult X overseas AI subscription."""

import argparse
import difflib
import re
import sys
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "Rules" / "AI-Overseas.list"
BEGIN = "# BEGIN GENERATED UPSTREAM RULES"
END = "# END GENERATED UPSTREAM RULES"
SOURCES = {
    "vpsdance": "https://raw.githubusercontent.com/VPSDance/ai-proxy-rules/main/rules/quantumult-x/global.list",
    "v2fly": "https://raw.githubusercontent.com/v2fly/domain-list-community/master/data/anthropic",
    "storevip": "https://raw.githubusercontent.com/storevip/Quantumult-X-Rules/main/AI.list",
}
HOST_TYPES = {"host", "host-suffix"}
DOMAIN = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}\Z")
APPROVED_CORE = set("""Augment Code|Black Forest Labs|Bolt.new|Cerebras|Character.AI|Civitai|
Cline|ClipDrop|CodeRabbit|Cohere|Continue|Cursor|DeepInfra|Descript|Devin|DuckDuckGo AI|
ElevenLabs|Factory|Fireworks AI|Gamma|Groq|Hugging Face|Ideogram|Inflection / Pi|Jasper|
JetBrains AI|Kilo|Kiro|LM Studio|Lovable|Luma AI|Midjourney|Mistral AI|Ollama|OpenCode|
OpenRouter|Otter.ai|Perplexity|Phind|Pika|Poe|Recraft|Replicate|Runway|Stability AI|Suno|
Synthesia|Tabnine|Together AI|Udio|v0|Windsurf|You.com""".replace("\n", "").split("|"))
SHARED = set("""google.com google.dev googleapis.com gstatic.com googleusercontent.com goog github.com
githubusercontent.com githubassets.com microsoft.com microsoft.net microsoftapp.net cloud.microsoft
bing.com msn.com live.com blob.core.windows.net webpubsub.azure.com azureedge.net azurefd.net
amazonaws.com api.aws aws.dev awsapps.com awsstatic.com amazonwebservices.com amazon.com
stripe.com stripe.network auth0.com cloudflare.com cloudflare.net cloudflareinsights.com
cloudinary.com b-cdn.net ghost.io sentry.io datadoghq.com intercom.io intercomcdn.com hcaptcha.com
growthbook.io usefathom.com statsigapi.net livekit.cloud imgix.net arkoselabs.com
adobe.com adobe.io facebook.com meta.com x.com twitter.com vercel.app netlify.app
replit.dev repl.co replit.app workers.dev pages.dev aws.com onrender.com
modelcontextprotocol.com modelcontextprotocol.io modelcontextprotocol.net modelcontextprotocol.org""".split())
BLOCKED = set("""ai.com sora.com deepseek.com kimi.com kimi.ai moonshot.ai qwen.ai qwen.com
doubao.com coze.com cici.com ciciai.com qoder.com trae.ai marscode.com minimax.io manus.im
novita.ai heygen.com lovart.ai youmind.ai youmind.com dify.ai z.ai example.com example.net example.org""".split())
SPECIAL = {
    "Anthropic": (("^(anthropic|claude)(-[a-z0-9]+)*\\.(ai|app|com|dev)$",), ()),
    "OpenAI": (("^(openai|chatgpt|oai(static|usercontent|statsig))(-[a-z0-9]+)*\\.(ai|com|dev)$",), (
        r"(?:openai[a-z0-9-]*|openaicom[a-z0-9-]*|production-openaicom[a-z0-9-]*)\.(?:azureedge\.net|blob\.core\.windows\.net|imgix\.net)",
        r"chatgpt-async-webps-prod-[a-z0-9-]+\.webpubsub\.azure\.com",
    )),
    "Google AI": ((), (
        r"(?:gemini|geminiweb|notebooklm|antigravity|aicode|aistudio|alkalicore|alkalimakersuite|webchannel-alkalimakersuite|appsgenaiserver|cloudaicompanion|cloudcode|generativelanguage)(?:-[a-z0-9]+)*\.(?:google\.com|googleapis\.com|gstatic\.com|clients[0-9]*\.google\.com)",
    )),
    "Copilot": ((r"githubcopilot\.com",), (
        r"production-copilot-host(?:-[a-z0-9-]+)?\.webpubsub\.azure\.com",
        r"copilot(?:-[a-z0-9-]+)?\.(?:githubusercontent\.com|microsoft\.com|cloud\.microsoft)",
        r"copilot[a-z0-9-]*\.blob\.core\.windows\.net",
    )),
    "Amazon Q Developer": ((), (
        r"(?:q|codewhisperer|aws-language-servers)\.[a-z]{2}-[a-z-]+-\d\.amazonaws\.com",
        r"q-developer-integration\.[a-z]{2}-[a-z-]+-\d\.api\.aws",
    )),
    "Adobe Firefly": ((), (r"firefly\.(?:adobe\.com|adobe\.io)",)),
    "Cloudflare AI": ((), (r"(?:gateway\.)?ai\.cloudflare\.com",)),
    "Meta AI": ((r"(?:meta\.ai|metaaiusercontent\.com|llama\.com)",), (r"ai\.meta\.com",)),
    "xAI": ((r"(?:x\.ai|grok(?:bot|usercontent|ipedia)?\.com)",), (r"grok\.x\.com",)),
}


def belongs(domain, suffix):
    return domain == suffix or domain.endswith("." + suffix)


def permitted_domain(domain):
    return (
        len(domain) <= 253
        and DOMAIN.fullmatch(domain)
        and not domain.endswith((".cn", ".local", ".test", ".invalid", ".example", ".internal"))
        and "telemetry" not in domain.split(".")[0]
        and not any(belongs(domain, root) for root in BLOCKED)
    )


def shared(domain):
    return any(belongs(domain, root) for root in SHARED)


def specialize(provider, kind, domain):
    own, dedicated_hosts = SPECIAL[provider]
    if any(re.fullmatch(pattern, domain) for pattern in dedicated_hosts):
        return ("host", domain)
    if not shared(domain) and any(re.fullmatch(pattern, domain) for pattern in own):
        return (kind, domain)
    return None


def parse_qx(document):
    provider = section = ""
    for line in document.splitlines():
        line = line.strip()
        if line.startswith("# ") and " / " in line:
            provider, section = line[2:].rsplit(" / ", 1)
        elif line and not line.startswith(("#", ";", "[")):
            items = [field.strip().lower() for field in line.split(",")]
            if len(items) == 3 and items[0] in HOST_TYPES:
                yield provider, section, items[0], items[1]


def parse_v2fly(document):
    for line in document.splitlines():
        fields = line.partition("#")[0].split()
        if len(fields) != 1:
            continue  # Skip tags (e.g. @telemetry), includes and non-host patterns.
        prefix, sep, value = fields[0].partition(":")
        if not sep:
            yield "host-suffix", prefix.lower()
        elif prefix in {"full", "domain"}:
            yield {"full": "host", "domain": "host-suffix"}[prefix], value.lower()


def candidates(documents):
    vps = list(parse_qx(documents["vpsdance"]))
    store = list(parse_qx(documents["storevip"]))
    v2 = list(parse_v2fly(documents["v2fly"]))
    for name, data, floor in (("VPSDance", vps, 180), ("storevip", store, 90), ("v2fly", v2, 8)):
        if len(data) < floor or not any(row[-1] == "anthropic.com" for row in data):
            raise ValueError(f"{name}: incomplete or unexpected upstream format; no files were written")
    required = {"Anthropic", "OpenAI", "Google AI", "Copilot"}
    if not required <= {provider for provider, section, _, _ in vps if section == "Core"}:
        raise ValueError("VPSDance: expected provider sections not found; no files were written")

    found = set()
    for provider, section, kind, domain in vps:
        if not permitted_domain(domain):
            continue
        if provider in SPECIAL:
            rule = specialize(provider, kind, domain)
            if rule:
                found.add(rule)
        elif section == "Core" and provider in APPROVED_CORE and not shared(domain):
            found.add((kind, domain))
    # The v2fly source is Anthropic-only. Never inherit tags or shared hosts.
    for kind, domain in v2:
        if permitted_domain(domain) and not shared(domain):
            found.add((kind, domain))
    # storevip is a flat aggregate. Only new entries in explicit provider scopes
    # are eligible, not arbitrary entries in the flat list.
    for _, _, kind, domain in store:
        if not permitted_domain(domain):
            continue
        for provider in SPECIAL:
            rule = specialize(provider, kind, domain)
            if rule:
                found.add(rule)
    return found


def split_target(current):
    lines = current.splitlines()
    if lines.count(BEGIN) != 1 or lines.count(END) != 1:
        raise ValueError("Expected a single pair of generated-section markers; no files were written")
    start, end = lines.index(BEGIN), lines.index(END)
    if start >= end:
        raise ValueError("Generated-section markers are reversed")
    return lines, start, end


def render(current, selected):
    lines, start, end = split_target(current)
    manual = {(kind, domain) for _, _, kind, domain in parse_qx("\n".join(lines[:start] + lines[end + 1:]))}
    existing = {domain for _, domain in manual}
    manual_suffixes = {domain for kind, domain in manual if kind == "host-suffix"}
    fresh = {(kind, domain) for kind, domain in selected if domain not in existing
             and not any(belongs(domain, root) for root in manual_suffixes)}
    new_suffixes = {domain for kind, domain in fresh if kind == "host-suffix"}
    fresh = {(kind, domain) for kind, domain in fresh if not any(
        belongs(domain, root) and (root != domain or kind == "host") for root in new_suffixes)}
    previous = {(kind, domain) for _, _, kind, domain in parse_qx("\n".join(lines[start + 1:end]))}
    if len(fresh - previous) > 45 or len(previous - fresh) > max(5, len(previous) // 3):
        raise ValueError("Unusually large change in generated rules; review upstream before publishing")
    generated = ["# Managed by Scripts/sync_ai_rules.py. Curated rules above are preserved."]
    generated.extend(f"{kind}, {domain}, proxy" for kind, domain in sorted(fresh, key=lambda rule: (rule[1], rule[0])))
    return "\n".join(lines[:start + 1] + generated + lines[end:]) + "\n"


def fetch(url):
    limit = 512 * 1024
    with urlopen(Request(url, headers={"User-Agent": "overseas-ai-rule-sync/1"}), timeout=15) as response:
        if response.geturl() != url:
            raise ValueError("Unexpected upstream redirect")
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Upstream file exceeds size limit")
    return data.decode("utf-8-sig")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="show a diff without writing")
    args = parser.parse_args()
    before = TARGET.read_text(encoding="utf-8")
    split_target(before)
    after = render(before, candidates({name: fetch(url) for name, url in SOURCES.items()}))
    if after == before:
        print("No eligible rule changes.")
        return 0
    if args.preview:
        sys.stdout.writelines(difflib.unified_diff(before.splitlines(True), after.splitlines(True), "current", "proposed"))
    else:
        temporary = TARGET.with_suffix(".list.tmp")
        temporary.write_text(after, encoding="utf-8")
        temporary.replace(TARGET)
        print("Updated generated rules.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as error:
        print(f"Rule sync stopped: {error}", file=sys.stderr)
        raise SystemExit(1)
