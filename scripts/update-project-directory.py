"""Refresh the public project directory without touching hand-written sections."""
import html
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"
FOCUS = {
    "Manipulaci-n-3D": "Neuro: hand-controlled 3D scenes, neural networks and holographic objects.",
    "EcoRAEE-Cloud": "AWStore: academic circular-commerce application; React, FastAPI and SQLite; local demo.",
    "Sistema-Empresarial": "BabyTech & Mobility: local storefront, inventory, financing and electronic-waste traceability.",
    "acortador-enlaces-aws": "Nexo: FastAPI URL shortener with DynamoDB, EC2, S3, CloudFormation and tests.",
    "EXAMEN1": "FRAME: React / FastAPI video platform with SQLite and local media.",
    "inspira-proyect": "Inspira: visual discovery interface, FastAPI and image storage.",
    "AES": "Academic AES transformations; original team credits: JR, ZR, MV and WJ.",
    "Decifrado_de_contrase-as": "Reserved repository; no source files currently published.",
    "Decifrado_de_contrase-as.": "Local combinatorial-search exercise.",
    "Bruteforce_SIR_Josue": "Local enumeration and algorithm-complexity exercise.",
    "Cifrado": "XOR text-transformation exercise.",
    "Add-round-key": "XOR operation on state and round-key matrices.",
    "Encriptador-Desencriptado-xor": "Python XOR encoding and decoding exercise.",
    "videotube-lite-": "Learning fork of LeirBaGMC: S3 deployment with GitHub Actions and OIDC.",
    "proyecto-inspira": "Earlier static mockup of Inspira.",
}
def safe(value):
    return html.escape(str(value or ""), quote=True).replace("|", "&#124;").replace("\n", " ").replace("[", "&#91;").replace("]", "&#93;")

def render_directory(repositories, owner):
    projects = [r for r in repositories if not r.get("private") and r["name"].lower() != owner.lower()]
    projects.sort(key=lambda r: (r["name"].startswith("skills-"), r["name"].lower()))
    lines = [f"**{len(projects)} public project repositories**, including learning labs and forks.", "", "| Repository | Focus |", "| :--- | :--- |"]
    for repo in projects:
        name = repo["name"]
        description = FOCUS.get(name) or repo.get("description") or "Project repository."
        url = "https://github.com/" + repo.get("full_name", owner + "/" + name)
        label = safe(name) + (" · learning fork" if repo.get("fork") else "")
        lines.append(f'| <a href="{safe(url)}">{label}</a> | {safe(description)} |')
    return "\n".join(lines)

def fetch_repositories(owner):
    result = []
    for page in range(1, 11):
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "public-profile-directory"}
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = "Bearer " + token
        request = Request(f"https://api.github.com/users/{owner}/repos?type=owner&per_page=100&page={page}", headers=headers)
        with urlopen(request, timeout=30) as response:
            batch = json.load(response)
        result.extend(batch)
        if len(batch) < 100:
            return result
    raise RuntimeError("Repository pagination limit reached; leaving README unchanged.")

def main():
    path = Path("README.md")
    content = path.read_text(encoding="utf-8-sig")
    if START not in content or END not in content:
        print("Project directory markers are not installed yet.")
        return
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "JosueRBorja")
    before, rest = content.split(START, 1)
    _, after = rest.split(END, 1)
    directory = render_directory(fetch_repositories(owner), owner)
    path.write_text(before + START + "\n\n" + directory + "\n\n" + END + after, encoding="utf-8")

if __name__ == "__main__":
    main()
