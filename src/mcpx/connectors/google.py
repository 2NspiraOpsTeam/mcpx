"""Google Workspace connector for MCPx."""

from __future__ import annotations

import os
from typing import Any

from mcpx.connectors.base import BaseConnector
from mcpx.models import CallResponse


class GoogleConnector(BaseConnector):
    """MCP-compatible Google Workspace connector.

    Supports: drive_search, docs_get, sheets_query, calendar_events
    """

    name = "google"

    def __init__(self, credentials_path: str | None = None) -> None:
        self.credentials_path = credentials_path or os.environ.get("GOOGLE_CREDENTIALS", "")
        if not self.credentials_path:
            raise ValueError("Google credentials required. Set GOOGLE_CREDENTIALS env var.")

    async def call(self, tool: str, params: dict[str, Any]) -> CallResponse:
        """Execute a Google Workspace tool call."""
        try:
            from google.oauth2.service_account import Credentials
            from googleapiclient.discovery import build

            creds = Credentials.from_service_account_file(
                self.credentials_path,
                scopes=[
                    "https://www.googleapis.com/auth/drive.readonly",
                    "https://www.googleapis.com/auth/documents.readonly",
                    "https://www.googleapis.com/auth/spreadsheets.readonly",
                    "https://www.googleapis.com/auth/calendar.readonly",
                ],
            )

            if tool == "drive_search":
                service = build("drive", "v3", credentials=creds)
                query = params.get("q", "mimeType='application/vnd.google-apps.folder'")
                result = service.files().list(q=query, fields="files(id, name, mimeType)").execute()
            elif tool == "docs_get":
                doc_id = params.get("doc_id", "")
                service = build("drive", "v3", credentials=creds)
                file_meta = service.files().get(fileId=doc_id, fields="name").execute()
                docs_service = build("docs", "v1", credentials=creds)
                body = docs_service.documents().get(documentId=doc_id).execute()
                result = {"metadata": file_meta, "content": body}
            elif tool == "sheets_query":
                sheet_id = params.get("spreadsheet_id", "")
                range_name = params.get("range", "Sheet1!A:Z")
                service = build("sheets", "v4", credentials=creds)
                result = service.spreadsheets().values().get(spreadsheetId=sheet_id, range=range_name).execute()
            elif tool == "calendar_events":
                calendar_id = params.get("calendar_id", "primary")
                time_min = params.get("time_min", "")
                time_max = params.get("time_max", "")
                service = build("calendar", "v3", credentials=creds)
                result = service.events().list(
                    calendarId=calendar_id,
                    timeMin=time_min,
                    timeMax=time_max,
                    maxResults=50,
                    singleEvents=True,
                    orderBy="startTime",
                ).execute()
            else:
                return CallResponse(success=False, error=f"Unknown Google tool: {tool}")

            return CallResponse(success=True, data=result)
        except Exception as e:
            return CallResponse(success=False, error=str(e))

    async def list_tools(self) -> list[dict[str, Any]]:
        """Return MCP-formatted tool definitions for Google Workspace."""
        return [
            {
                "name": "google_drive_search",
                "description": "Search Google Drive files",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "q": {"type": "string", "description": "Drive search query"},
                    },
                    "required": ["q"],
                },
            },
            {
                "name": "google_docs_get",
                "description": "Get a Google Docs document by ID",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "doc_id": {"type": "string"},
                    },
                    "required": ["doc_id"],
                },
            },
            {
                "name": "google_sheets_query",
                "description": "Query a Google Sheets range",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "spreadsheet_id": {"type": "string"},
                        "range": {"type": "string"},
                    },
                    "required": ["spreadsheet_id"],
                },
            },
            {
                "name": "google_calendar_events",
                "description": "List Google Calendar events",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "calendar_id": {"type": "string"},
                        "time_min": {"type": "string", "format": "date-time"},
                        "time_max": {"type": "string", "format": "date-time"},
                    },
                },
            },
        ]
