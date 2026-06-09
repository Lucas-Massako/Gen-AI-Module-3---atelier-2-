#!/usr/bin/env python3
"""Serveur MCP stdio — Atelier 2 Gen AI."""

import asyncio
import logging

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from tools import TOOL_HANDLERS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

app = Server("mon-serveur-mcp")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_disk_usage",
            description="Calcule la taille d'un dossier en mégaoctets.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Chemin local"},
                },
                "required": ["path"],
            },
        ),
        Tool(
            name="get_system_info",
            description="Renvoie des informations système (OS, processeur, heure).",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        Tool(
            name="search_wikipedia",
            description="Recherche un sujet sur Wikipedia et renvoie un résumé.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Terme à rechercher"},
                    "lang": {
                        "type": "string",
                        "description": "Code langue Wikipedia (fr, en…). Défaut : fr.",
                    },
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="list_work_directory",
            description="Liste les fichiers d'un dossier de travail personnel.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Chemin du dossier (défaut : ~/mon_agent)",
                    },
                },
                "required": [],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        return [TextContent(type="text", text=f"Erreur : outil inconnu '{name}'")]

    try:
        result = handler(arguments or {})
        logger.info("Outil %s exécuté avec succès", name)
        return [TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.exception("Erreur lors de l'exécution de %s", name)
        return [TextContent(type="text", text=f"Erreur lors de l'exécution : {e}")]


async def main():
    logger.info("Démarrage du serveur MCP mon-serveur-mcp...")
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options(),
        )


if __name__ == "__main__":
    asyncio.run(main())
