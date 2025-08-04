import asyncio
import json
from typing import Dict, Set, Optional
from datetime import datetime
from fastapi import WebSocket, WebSocketDisconnect
from websocket.models import ContactLogStreamMessage, ContactLogEntry, WebSocketConnection


class WebSocketManager:
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_connections: Dict[str, Set[str]] = {}  # user_email -> set of connection_ids
        self.connection_info: Dict[str, WebSocketConnection] = {}
    
    async def connect(self, websocket: WebSocket, user_email: str) -> str:
        await websocket.accept()
        
        connection_id = f"{user_email}_{datetime.utcnow().timestamp()}_{id(websocket)}"
        
        self.active_connections[connection_id] = websocket
        self.connection_info[connection_id] = WebSocketConnection(
            user_email=user_email,
            connection_id=connection_id
        )
        
        if user_email not in self.user_connections:
            self.user_connections[user_email] = set()
        self.user_connections[user_email].add(connection_id)
        
        print(f"WebSocket connected: {connection_id} for user: {user_email}")
        return connection_id
    
    def disconnect(self, connection_id: str):
        if connection_id in self.active_connections:
            user_email = self.connection_info[connection_id].user_email
            del self.active_connections[connection_id]
            del self.connection_info[connection_id]
            
            if user_email in self.user_connections:
                self.user_connections[user_email].discard(connection_id)
                if not self.user_connections[user_email]:
                    del self.user_connections[user_email]
            
            print(f"WebSocket disconnected: {connection_id}")
    
    async def send_personal_message(self, message: str, connection_id: str):
        if connection_id in self.active_connections:
            try:
                await self.active_connections[connection_id].send_text(message)
            except Exception as e:
                print(f"Error sending message to {connection_id}: {e}")
                self.disconnect(connection_id)
    
    async def broadcast_to_user(self, message: str, user_email: str):
        if user_email in self.user_connections:
            connection_ids = list(self.user_connections[user_email])
            for connection_id in connection_ids:
                await self.send_personal_message(message, connection_id)
    
    async def broadcast_contact_log(self, contact_log_entry: ContactLogEntry):
        message = ContactLogStreamMessage(
            data={
                "recruiter_id": contact_log_entry.recruiter_id,
                "recruiter_name": contact_log_entry.recruiter_name,
                "timestamp": contact_log_entry.timestamp.isoformat(),
                "status": contact_log_entry.status,
                "notes": contact_log_entry.notes,
                "user_email": contact_log_entry.user_email
            }
        )
        
        message_json = message.model_dump_json()
        await self.broadcast_to_user(message_json, contact_log_entry.user_email)
    
    async def get_connection_count(self) -> int:
        return len(self.active_connections)
    
    async def get_user_connection_count(self, user_email: str) -> int:
        return len(self.user_connections.get(user_email, set()))


websocket_manager = WebSocketManager() 