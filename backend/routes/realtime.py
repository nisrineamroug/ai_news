"""
Real-Time WebSocket Endpoints
Streams live article and analytics events to connected clients
"""
import logging
import json
from typing import Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
import asyncio

from backend.utils.event_broadcaster import (
    get_broadcaster,
    CHANNEL_BRONZE, CHANNEL_SILVER, CHANNEL_GOLD, CHANNEL_PIPELINE
)
from backend.utils.event_broadcaster import REDIS_AVAILABLE

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/realtime", tags=["realtime"])

# Track active WebSocket connections
active_connections: Set[WebSocket] = set()

# Check Redis availability
if not REDIS_AVAILABLE:
    logger.warning("⚠️ Redis not available - WebSocket endpoints will be limited")


class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"✅ WebSocket connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        logger.info(f"❌ WebSocket disconnected. Total: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Failed to send message to client: {e}")
                disconnected.add(connection)
        
        # Clean up disconnected connections
        for conn in disconnected:
            self.active_connections.discard(conn)


manager = ConnectionManager()


@router.websocket("/ws/events")
async def websocket_events(websocket: WebSocket):
    """
    WebSocket endpoint for real-time event streaming.
    Streams events from Bronze, Silver, Gold, and Pipeline channels.
    
    Usage:
        const ws = new WebSocket('ws://localhost:8000/realtime/ws/events');
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            console.log('Event:', data);
        };
    """
    await manager.connect(websocket)
    broadcaster = await get_broadcaster()
    
    # Subscribe to all event channels
    try:
        # Create a single subscription for all channels
        pubsub = await broadcaster.subscribe(
            CHANNEL_BRONZE, CHANNEL_SILVER, CHANNEL_GOLD, CHANNEL_PIPELINE
        )
        
        # Listen for messages from any of the subscribed channels
        async def listen_and_relay():
            async for message in pubsub.listen():
                if message['type'] == 'message':
                    try:
                        data = json.loads(message['data'])
                        await websocket.send_json(data)
                    except Exception as e:
                        logger.error(f"Failed to relay message: {e}")
        
        # Also handle incoming messages from client
        async def listen_client():
            while True:
                try:
                    data = await websocket.receive_json()
                    # Echo back or handle specific commands
                    if data.get('cmd') == 'ping':
                        await websocket.send_json({"type": "pong"})
                except WebSocketDisconnect:
                    break
        
        # Run both tasks concurrently
        await asyncio.gather(
            listen_and_relay(),
            listen_client()
        )
        
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)
        # Cleanup pubsub
        if pubsub:
            await pubsub.unsubscribe()
            await pubsub.close()


@router.websocket("/ws/bronze")
async def websocket_bronze(websocket: WebSocket):
    """WebSocket endpoint for Bronze layer events only"""
    await manager.connect(websocket)
    broadcaster = await get_broadcaster()
    
    try:
        pubsub = await broadcaster.subscribe(CHANNEL_BRONZE)
        
        async def listen():
            async for message in pubsub.listen():
                if message['type'] == 'message':
                    try:
                        data = json.loads(message['data'])
                        await websocket.send_json(data)
                    except Exception as e:
                        logger.error(f"Failed to relay Bronze message: {e}")
        
        async def listen_client():
            while True:
                try:
                    await websocket.receive_json()
                except WebSocketDisconnect:
                    break
        
        await asyncio.gather(listen(), listen_client())
        
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)
        if pubsub:
            await pubsub.unsubscribe()
            await pubsub.close()


@router.websocket("/ws/silver")
async def websocket_silver(websocket: WebSocket):
    """WebSocket endpoint for Silver layer events only"""
    await manager.connect(websocket)
    broadcaster = await get_broadcaster()
    
    try:
        pubsub = await broadcaster.subscribe(CHANNEL_SILVER)
        
        async def listen():
            async for message in pubsub.listen():
                if message['type'] == 'message':
                    try:
                        data = json.loads(message['data'])
                        await websocket.send_json(data)
                    except Exception as e:
                        logger.error(f"Failed to relay Silver message: {e}")
        
        async def listen_client():
            while True:
                try:
                    await websocket.receive_json()
                except WebSocketDisconnect:
                    break
        
        await asyncio.gather(listen(), listen_client())
        
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)
        if pubsub:
            await pubsub.unsubscribe()
            await pubsub.close()


@router.websocket("/ws/gold")
async def websocket_gold(websocket: WebSocket):
    """WebSocket endpoint for Gold layer events only"""
    await manager.connect(websocket)
    broadcaster = await get_broadcaster()
    
    try:
        pubsub = await broadcaster.subscribe(CHANNEL_GOLD)
        
        async def listen():
            async for message in pubsub.listen():
                if message['type'] == 'message':
                    try:
                        data = json.loads(message['data'])
                        await websocket.send_json(data)
                    except Exception as e:
                        logger.error(f"Failed to relay Gold message: {e}")
        
        async def listen_client():
            while True:
                try:
                    await websocket.receive_json()
                except WebSocketDisconnect:
                    break
        
        await asyncio.gather(listen(), listen_client())
        
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)
        if pubsub:
            await pubsub.unsubscribe()
            await pubsub.close()
