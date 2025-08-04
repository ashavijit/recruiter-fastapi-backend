from datetime import datetime, timedelta
from typing import List, Optional
from bson import ObjectId
from database import get_collection
from recruiter.models import RecruiterCreate, RecruiterUpdate, Recruiter, ContactLogEntry


class RecruiterService:
    def __init__(self):
        self._collection = None
    
    @property
    def collection(self):
        if self._collection is None:
            self._collection = get_collection("recruiters")
        return self._collection
    
    async def create_recruiter(self, recruiter_data: RecruiterCreate, user_email: str) -> Recruiter:
        existing_recruiter = await self.collection.find_one({
            "email": recruiter_data.email,
            "user_email": user_email
        })
        
        if existing_recruiter:
            raise ValueError(f"Recruiter with email {recruiter_data.email} already exists")
        
        recruiter_doc = {
            **recruiter_data.model_dump(),
            "user_email": user_email,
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
        """Get all recruiters for a user with optional filters."""
        query = {"user_email": user_email}
        
        if filters:
            if filters.get("follow_up_due"):
                today = datetime.utcnow()
                query["$and"] = [
                    {"last_follow_up": {"$lte": today - timedelta(days=1)}},
                    {"follow_ups_sent": {"$lt": "$max_follow_ups"}}
                ]
            
            if filters.get("max_follow_ups_reached"):
                query["follow_ups_sent"] = {"$gte": "$max_follow_ups"}
            
            if filters.get("company"):
                query["company"] = {"$regex": filters["company"], "$options": "i"}
        
        cursor = self.collection.find(query).sort("created_at", -1)
        recruiters = []
        async for doc in cursor:
            recruiters.append(self._document_to_recruiter(doc))
        
        return recruiters
    
    async def get_recruiter(self, recruiter_id: str, user_email: str) -> Optional[Recruiter]:
        """Get a specific recruiter by ID."""
        try:
            doc = await self.collection.find_one({
                "_id": ObjectId(recruiter_id),
                "user_email": user_email
            })
            return self._document_to_recruiter(doc) if doc else None
        except:
            return None
    
    async def update_recruiter(self, recruiter_id: str, update_data: RecruiterUpdate, user_email: str) -> Optional[Recruiter]:
        try:
            update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
            update_dict["updated_at"] = datetime.utcnow()
            
            result = await self.collection.update_one(
                {"_id": ObjectId(recruiter_id), "user_email": user_email},
                {"$set": update_dict}
            )
            
            if result.modified_count:
                return await self.get_recruiter(recruiter_id, user_email)
            return None
        except:
            return None
    
    async def delete_recruiter(self, recruiter_id: str, user_email: str) -> bool:
        try:
            result = await self.collection.delete_one({
                "_id": ObjectId(recruiter_id),
                "user_email": user_email
            })
            return result.deleted_count > 0
        except:
            return False
    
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
            
            return result.modified_count > 0
        except:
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
        
        # Find recruiters where:
        # 1. follow_ups_sent < max_follow_ups
        # 2. last_follow_up + follow_up_interval <= today
        # OR last_follow_up is None (never sent)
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
        """Convert MongoDB document to Recruiter model."""
        if not doc:
            return None
        
        # Convert contact_log entries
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