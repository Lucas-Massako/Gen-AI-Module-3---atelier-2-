# mon_serveur_mcp — Atelier 2 Gen AI (Module 3)

Serveur **MCP** (Model Context Protocol) en Python, réalisé dans le cadre de l'**Atelier 2 — Construire son serveur MCP**.

Les outils Python sont exposés une seule fois et réutilisables par **Claude Desktop** et **Cursor** (ou tout autre client MCP compatible).

---

## Structure du projet

```
mon_serveur_mcp/
├── server.py        ← serveur MCP (transport stdio)
├── tools.py         ← fonctions exposées comme outils
├── pyproject.toml   ← métadonnées et dépendances
└── README.md
```

---

## Ce qui est en place

### Outils exposés

| Outil | Type | Description |
|---|---|---|
| `get_disk_usage` | Base TP | Calcule la taille d'un dossier en Mo |
| `get_system_info` | Simple — système | OS, processeur, version Python, heure locale |
| `search_wikipedia` | Simple — API publique | Recherche Wikipedia (FR/EN) |
| `list_work_directory` | Personnel | Liste les fichiers d'un dossier de travail (défaut : `~/mon_agent`) |

### Serveur (`server.py`)

- Transport **stdio** (recommandé par la spec MCP).
- Décorateurs `@app.list_tools()` et `@app.call_tool()`.
- Gestion d'erreurs : les exceptions sont capturées et renvoyées au client (le serveur ne crashe pas).
- Logs sur **stderr** uniquement (stdout réservé au protocole MCP).

---

## Installation

**Prérequis :** Python 3.10+

```bash
cd mon_serveur_mcp
pip install mcp
```

Ou avec le fichier projet :

```bash
pip install -e .
```

### Vérifier que le serveur démarre

```bash
python server.py
```

Le processus reste en attente (stdio) — c'est normal. Il est lancé automatiquement par Claude Desktop ou Cursor.  
Appuyez sur `Ctrl+C` pour l'arrêter manuellement.

---

## Brancher dans Cursor

Fichier de config : `~/.cursor/mcp.json`  
Sur Windows : `C:\Users\Lucas\.cursor\mcp.json`

```json
{
  "mcpServers": {
    "mon-serveur": {
      "command": "py",
      "args": ["C:\\Users\\Lucas\\mon_serveur_mcp\\server.py"]
    }
  }
}
```

> Adaptez le chemin si vous travaillez sur Mac : `/Users/vous/mon_serveur_mcp/server.py`  
> Sur Mac, remplacez `"py"` par `"python3"`.

Redémarrez Cursor. Vos outils apparaissent dans la liste MCP du chat.

---

## Brancher dans Claude Desktop

**macOS :** `~/Library/Application Support/Claude/claude_desktop_config.json`  
**Windows :** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "mon-serveur": {
      "command": "py",
      "args": ["C:\\Users\\Lucas\\mon_serveur_mcp\\server.py"]
    }
  }
}
```

Redémarrez Claude Desktop. L'icône MCP apparaît dans l'interface.

---

## Questions de test

1. *« Quelle taille fait mon dossier Downloads ? »*  
   → `get_disk_usage`

2. *« Donne-moi les infos système de ma machine. »*  
   → `get_system_info`

3. *« Cherche sur Wikipedia ce qu'est le Model Context Protocol, puis liste les fichiers de mon dossier mon_agent. »*  
   → `search_wikipedia` + `list_work_directory`

---

## Critères de réussite de l'atelier

| Critère | Statut |
|---|---|
| Projet `mon_serveur_mcp/` initialisé | ✅ |
| Serveur démarre sans erreur (`python server.py`) | ✅ |
| 2 outils utiles (simple + personnel) | ✅ |
| Config client documentée (Cursor / Claude Desktop) | ✅ |
| Les erreurs ne crashent pas le serveur | ✅ |

---

## Contexte matériel

Comme pour l'Atelier 1, le développement a été fait sur un **Mac Intel 2020** avec des ressources limitées. Le serveur MCP lui-même est léger (pas de LLM local) ; la contrainte matérielle concerne surtout l'usage des agents IA qui consomment le serveur, pas le serveur en tant que tel.

---

## Lien avec l'Atelier 1

L'outil personnel `list_work_directory` pointe par défaut vers le dossier `~/mon_agent` créé lors de l'Atelier 1 (agent ReAct). Les deux ateliers se complètent : l'un code un agent from scratch, l'autre expose des outils via le protocole standard MCP.
