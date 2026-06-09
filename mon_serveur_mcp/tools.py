import json
import os
import platform
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path


def get_disk_usage(path: str) -> str:
    """Calcule la taille totale d'un dossier en mégaoctets."""
    p = Path(path).expanduser()
    if not p.exists():
        return f"Erreur : le chemin {path} n'existe pas."
    if not p.is_dir():
        return f"Erreur : {path} n'est pas un dossier."

    total_bytes = sum(f.stat().st_size for f in p.rglob("*") if f.is_file())
    return f"{total_bytes / 1024 / 1024:.1f} Mo"


def get_system_info() -> str:
    """Renvoie des informations système (OS, machine, processeur, heure locale)."""
    return (
        f"OS : {platform.system()} {platform.release()}\n"
        f"Machine : {platform.machine()}\n"
        f"Processeur : {platform.processor() or 'inconnu'}\n"
        f"Python : {platform.python_version()}\n"
        f"Heure locale : {datetime.now().isoformat()}"
    )


def search_wikipedia(query: str, lang: str = "fr") -> str:
    """Recherche un sujet sur Wikipedia et renvoie un résumé du premier résultat."""
    headers = {"User-Agent": "mon_serveur_mcp/1.0 (atelier-gen-ai; contact@local)"}

    params = urllib.parse.urlencode(
        {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "utf8": 1,
        }
    )
    search_url = f"https://{lang}.wikipedia.org/w/api.php?{params}"
    search_request = urllib.request.Request(search_url, headers=headers)

    with urllib.request.urlopen(search_request, timeout=10) as response:
        data = json.loads(response.read().decode("utf-8"))

    results = data.get("query", {}).get("search", [])
    if not results:
        return f"Aucun résultat Wikipedia pour « {query} »."

    page = results[0]
    title = page["title"]

    extract_params = urllib.parse.urlencode(
        {
            "action": "query",
            "prop": "extracts",
            "exintro": 1,
            "explaintext": 1,
            "titles": title,
            "format": "json",
        }
    )
    extract_url = f"https://{lang}.wikipedia.org/w/api.php?{extract_params}"
    extract_request = urllib.request.Request(extract_url, headers=headers)

    with urllib.request.urlopen(extract_request, timeout=10) as response:
        extract_data = json.loads(response.read().decode("utf-8"))

    pages = extract_data.get("query", {}).get("pages", {})
    extract = next(iter(pages.values()), {}).get("extract", "")

    return f"{title}\n\n{extract[:1500]}"


def list_work_directory(path: str = "~/mon_agent") -> str:
    """Liste les fichiers d'un dossier de travail personnel avec taille et date de modification."""
    root = Path(path).expanduser()
    if not root.exists():
        return f"Erreur : le dossier {path} n'existe pas."
    if not root.is_dir():
        return f"Erreur : {path} n'est pas un dossier."

    entries = []
    for entry in sorted(root.iterdir()):
        if entry.is_file():
            stat = entry.stat()
            size_kb = stat.st_size / 1024
            modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
            entries.append(f"- {entry.name} ({size_kb:.1f} Ko, modifié le {modified})")
        elif entry.is_dir():
            entries.append(f"- {entry.name}/ (dossier)")

    if not entries:
        return f"Le dossier {root} est vide."

    return f"Dossier : {root}\n" + "\n".join(entries)


TOOL_HANDLERS = {
    "get_disk_usage": lambda args: get_disk_usage(args["path"]),
    "get_system_info": lambda _args: get_system_info(),
    "search_wikipedia": lambda args: search_wikipedia(
        args["query"], args.get("lang", "fr")
    ),
    "list_work_directory": lambda args: list_work_directory(args.get("path", "~/mon_agent")),
}
