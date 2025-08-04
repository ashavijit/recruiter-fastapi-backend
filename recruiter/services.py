from datetime import datetime
from typing import List, Optional
from bson import ObjectId
from database import get_collection
from recruiter.models import Recruiter, RecruiterCreate, RecruiterUpdate, ContactLogEntry
from websocket.manager import websocket_manager
from websocket.models import ContactLogEntry as WSContactLogEntry


class RecruiterService:
    def __init__(self):
        pass
    
    @property
    def collection(self):
        return get_collection("recruiters")
    
    async def create_recruiter(self, recruiter_data: RecruiterCreate, user_email: str) -> Recruiter:
        existing_recruiter = await self.collection.find_one({
            "email": recruiter_data.email,
            "user_email": user_email
        })
        
        if existing_recruiter:
            raise ValueError("A recruiter with this email already exists")
        
        recruiter_doc = {
            "user_email": user_email,
            "name": recruiter_data.name,
            "email": recruiter_data.email,
            "position": recruiter_data.position,
            "company": recruiter_data.company,
            "notes": recruiter_data.notes,
            "follow_up_interval": recruiter_data.follow_up_interval,
            "max_follow_ups": recruiter_data.max_follow_ups,
            "last_follow_up": None,
            "follow_ups_sent": 0,
            "contact_log": [],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await self.collection.insert_one(recruiter_doc)
        recruiter_doc["_id"] = result.inserted_id
        
        return self._document_to_recruiter(recruiter_doc)
    
    async def get_recruiters(self, user_email: str, filters: Optional[dict] = None) -> List[Recruiter]:
        query = {"user_email": user_email}
        
        if filters:
            if filters.get("company"):
                query["company"] = {"$regex": filters["company"], "$options": "i"}
        
        cursor = self.collection.find(query)
        recruiters = []
        async for doc in cursor:
            recruiters.append(self._document_to_recruiter(doc))
        
        if filters:
            if filters.get("follow_up_due"):
                recruiters = [r for r in recruiters if self._is_follow_up_due(r)]
            if filters.get("max_follow_ups_reached"):
                recruiters = [r for r in recruiters if r.follow_ups_sent >= r.max_follow_ups]
        
        return recruiters
    
    async def get_recruiter(self, recruiter_id: str, user_email: str) -> Optional[Recruiter]:
        doc = await self.collection.find_one({
            "_id": ObjectId(recruiter_id),
            "user_email": user_email
        })
        
        return self._document_to_recruiter(doc) if doc else None
    
    async def update_recruiter(self, recruiter_id: str, update_data: RecruiterUpdate, user_email: str) -> Optional[Recruiter]:
        update_fields = {}
        for field, value in update_data.model_dump(exclude_unset=True).items():
            if value is not None:
                update_fields[field] = value
        
        if update_fields:
            update_fields["updated_at"] = datetime.utcnow()
            
            result = await self.collection.update_one(
                {"_id": ObjectId(recruiter_id), "user_email": user_email},
                {"$set": update_fields}
            )
            
            if result.modified_count > 0:
                return await self.get_recruiter(recruiter_id, user_email)
        
        return None
    
    async def delete_recruiter(self, recruiter_id: str, user_email: str) -> bool:
        result = await self.collection.delete_one({
            "_id": ObjectId(recruiter_id),
            "user_email": user_email
        })
        
        return result.deleted_count > 0
    
    async def add_contact_log(self, recruiter_id: str, status: str, notes: Optional[str] = None, user_email: str = None) -> bool:
        try:
            log_entry = {
                "timestamp": datetime.utcnow(),
                "status": status,
                "notes": notes
            }
            
            query = {"_id": ObjectId(recruiter_id)}
            if user_email:
                query["user_email"] = user_email
            
            result = await self.collection.update_one(
                query,
                {
                    "$push": {"contact_log": log_entry},
                    "$set": {"updated_at": datetime.utcnow()}
                }
            )
            
            if result.modified_count > 0:
                recruiter = await self.get_recruiter(recruiter_id, user_email)
                if recruiter:
                    ws_contact_log = WSContactLogEntry(
                        recruiter_id=recruiter_id,
                        recruiter_name=recruiter.name,
                        timestamp=log_entry["timestamp"],
                        status=status,
                        notes=notes,
                        user_email=user_email
                    )
                    
                    try:
                        await websocket_manager.broadcast_contact_log(ws_contact_log)
                    except Exception as e:
                        print(f"Failed to broadcast contact log via WebSocket: {e}")
                
                return True
            
            return False
        except Exception as e:
            print(f"Error adding contact log: {e}")
            return False
    
    async def update_follow_up_status(self, recruiter_id: str, user_email: str) -> bool:
        try:
            result = await self.collection.update_one(
                {"_id": ObjectId(recruiter_id), "user_email": user_email},
                {
                    "$set": {
                        "last_follow_up": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    },
                    "$inc": {"follow_ups_sent": 1}
                }
            )
            
            return result.modified_count > 0
        except:
            return False
    
    async def get_recruiters_due_for_follow_up(self) -> List[Recruiter]:
        today = datetime.utcnow()
        
        pipeline = [
            {
                "$match": {
                    "$expr": {
                        "$and": [
                            {"$lt": ["$follow_ups_sent", "$max_follow_ups"]},
                            {
                                "$or": [
                                    {"$eq": ["$last_follow_up", None]},
                                    {
                                        "$lte": [
                                            {"$add": ["$last_follow_up", {"$multiply": ["$follow_up_interval", 24*60*60*1000]}]},
                                            today
                                        ]
                                    }
                                ]
                            }
                        ]
                    }
                }
            }
        ]
        
        cursor = self.collection.aggregate(pipeline)
        recruiters = []
        async for doc in cursor:
            recruiters.append(self._document_to_recruiter(doc))
        
        return recruiters
    
    def _document_to_recruiter(self, doc: dict) -> Recruiter:
        if not doc:
            return None
        
        contact_log = []
        for log_entry in doc.get("contact_log", []):
            contact_log.append(ContactLogEntry(**log_entry))
        
        return Recruiter(
            id=str(doc["_id"]),
            user_email=doc["user_email"],
            name=doc["name"],
            email=doc["email"],
            position=doc["position"],
            company=doc["company"],
            notes=doc.get("notes"),
            follow_up_interval=doc["follow_up_interval"],
            max_follow_ups=doc["max_follow_ups"],
            last_follow_up=doc.get("last_follow_up"),
            follow_ups_sent=doc["follow_ups_sent"],
            contact_log=contact_log,
            created_at=doc["created_at"],
            updated_at=doc["updated_at"]
        )
    
    def _is_follow_up_due(self, recruiter: Recruiter) -> bool:
        if recruiter.follow_ups_sent >= recruiter.max_follow_ups:
            return False
        
        if not recruiter.last_follow_up:
            return True
        
        days_since_last_follow_up = (datetime.utcnow() - recruiter.last_follow_up).days
        return days_since_last_follow_up >= recruiter.follow_up_interval


recruiter_service = RecruiterService() 