from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, Query
from typing import Optional
import json
from datetime import datetime

from websocket.manager import websocket_manager
from websocket.models import ContactLogEntry
from middleware.auth import get_current_user_websocket
from utils.response import success_response, error_response

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws/contact-logs/{user_email}")
async def websocket_contact_logs(
    websocket: WebSocket,
    user_email: str,
    token: Optional[str] = Query(None)
):
    try:
        if not token:
            await websocket.close(code=4001, reason="Authentication token required")
            return
        
        try:
            authenticated_user = await get_current_user_websocket(token)
            if authenticated_user != user_email:
                await websocket.close(code=4003, reason="Unauthorized access")
                return
        except Exception as e:
            await websocket.close(code=4001, reason="Invalid authentication token")
            return
        
        connection_id = await websocket_manager.connect(websocket, user_email)
        
        await websocket_manager.send_personal_message(
            json.dumps({
                "type": "connection_established",
                "data": {
                    "connection_id": connection_id,
                    "user_email": user_email,
                    "timestamp": datetime.utcnow().isoformat(),
                    "message": "WebSocket connection established for contact log streaming"
                }
            }),
            connection_id
        )
        
        try:
            while True:
                data = await websocket.receive_text()
                
                try:
                    message = json.loads(data)
                    
                    if message.get("type") == "ping":
                        await websocket_manager.send_personal_message(
                            json.dumps({
                                "type": "pong",
                                "data": {
                                    "timestamp": datetime.utcnow().isoformat()
                                }
                            }),
                            connection_id
                        )
                    elif message.get("type") == "get_connection_info":
                        await websocket_manager.send_personal_message(
                            json.dumps({
                                "type": "connection_info",
                                "data": {
                                    "connection_id": connection_id,
                                    "user_email": user_email,
                                    "connected_at": websocket_manager.connection_info[connection_id].connected_at.isoformat(),
                                    "total_connections": await websocket_manager.get_connection_count(),
                                    "user_connections": await websocket_manager.get_user_connection_count(user_email)
                                }
                            }),
                            connection_id
                        )
                    else:
                        await websocket_manager.send_personal_message(
                            json.dumps({
                                "type": "echo",
                                "data": {
                                    "original_message": message,
                                    "timestamp": datetime.utcnow().isoformat()
                                }
                            }),
                            connection_id
                        )
                        
                except json.JSONDecodeError:
                    await websocket_manager.send_personal_message(
                        json.dumps({
                            "type": "error",
                            "data": {
                                "message": "Invalid JSON format",
                                "timestamp": datetime.utcnow().isoformat()
                            }
                        }),
                        connection_id
                    )
                    
        except WebSocketDisconnect:
            print(f"WebSocket disconnected: {connection_id}")
        except Exception as e:
            print(f"WebSocket error for {connection_id}: {e}")
        finally:
            websocket_manager.disconnect(connection_id)
            
    except Exception as e:
        print(f"WebSocket connection error: {e}")
        try:
            await websocket.close(code=1011, reason="Internal server error")
        except:
            pass


@router.get("/ws/status")
async def get_websocket_status():
    try:
        total_connections = await websocket_manager.get_connection_count()
        active_users = len(websocket_manager.user_connections)
        
        return success_response(
            data={
                "total_connections": total_connections,
                "active_users": active_users,
                "status": "running"
            },
            message="WebSocket status retrieved successfully"
        )
    except Exception as e:
        return error_response(message="Failed to get WebSocket status", details=str(e))


@router.get("/ws/user-status/{user_email}")
async def get_user_websocket_status(
    user_email: str,
    current_user: str = Depends(get_current_user_websocket)
):
    try:
        if current_user != user_email:
            return error_response(message="Unauthorized access", status_code=403)
        
        connection_count = await websocket_manager.get_user_connection_count(user_email)
        
        return success_response(
            data={
                "user_email": user_email,
                "connection_count": connection_count,
                "is_connected": connection_count > 0
            },
            message="User WebSocket status retrieved successfully"
        )
    except Exception as e:
        return error_response(message="Failed to get user WebSocket status", details=str(e)) 