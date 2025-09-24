from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from dotenv import load_dotenv
from pathlib import Path
import os
import uuid
import re

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="Indiana IC Codes Search API")

# Create API router
api_router = APIRouter(prefix="/api")

# Models
class ICCode(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    ic_code: str
    title: str
    description: str
    classification_type: str  # "infraction", "misdemeanor", "felony"
    classification_level: str  # "A", "B", "C" for infractions/misdemeanors, "1"-"6" for felonies
    full_classification: str  # e.g., "Class A Misdemeanor", "Level 3 Felony", "Class C Infraction"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ICCodeCreate(BaseModel):
    ic_code: str
    title: str
    description: str
    classification_type: str
    classification_level: str
    full_classification: str

class SearchHistory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    search_term: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Favorite(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    ic_code_id: str
    ic_code: str
    title: str
    description: str
    full_classification: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class FavoriteCreate(BaseModel):
    ic_code_id: str

# Initialize sample data
@app.on_event("startup")
async def startup_event():
    # Check if data already exists
    existing_count = await db.ic_codes.count_documents({})
    if existing_count == 0:
        # Insert sample IC codes
        sample_codes = [
            {
                "ic_code": "9-21-5-2",
                "title": "Maximum Speed Limits",
                "description": "Maximum Speed Limits; Violation",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "35-42-1-1",
                "title": "Murder",
                "description": "Murder; Knowingly or intentionally killing another human being",
                "classification_type": "felony",
                "classification_level": "Murder",
                "full_classification": "Murder (45 years to life)"
            },
            {
                "ic_code": "35-42-2-1",
                "title": "Battery",
                "description": "Battery; Knowingly or intentionally touching another person in a rude, insolent, or angry manner",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-43-4-2",
                "title": "Theft",
                "description": "Theft; Knowingly or intentionally exerting unauthorized control over property",
                "classification_type": "varying",
                "classification_level": "A-6",
                "full_classification": "Class A Misdemeanor to Level 6 Felony (by value)"
            },
            {
                "ic_code": "9-21-8-52",
                "title": "Reckless Driving",
                "description": "Reckless Driving; Operating a vehicle with willful or wanton disregard for safety",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "35-45-2-1",
                "title": "Intimidation",
                "description": "Intimidation; Communicating a threat to another person with intent to cause fear",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-48-4-1",
                "title": "Possession of Marijuana",
                "description": "Possession of Marijuana; Knowingly or intentionally possessing marijuana",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "9-30-5-3",
                "title": "Operating While Intoxicated",
                "description": "Operating While Intoxicated (OWI); Operating a vehicle while intoxicated",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "35-43-5-1",
                "title": "Burglary",
                "description": "Burglary; Breaking and entering a building with intent to commit a felony or theft",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-42-4-1",
                "title": "Rape",
                "description": "Rape; Sexual intercourse without consent",
                "classification_type": "felony",
                "classification_level": "3",
                "full_classification": "Level 3 Felony"
            },
            {
                "ic_code": "9-21-3-7",
                "title": "Following Too Closely",
                "description": "Following Too Closely; Following another vehicle more closely than reasonable",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "35-47-4-5",
                "title": "Carrying Handgun Without License",
                "description": "Carrying Handgun Without License; Carrying a handgun without proper licensing",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-21-17-4",
                "title": "Texting While Driving",
                "description": "Texting While Driving; Using a telecommunications device while operating a motor vehicle",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "35-44.1-2-1",
                "title": "Obstruction of Justice",
                "description": "Obstruction of Justice; Interfering with law enforcement or judicial proceedings",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-46-1-4",
                "title": "Public Intoxication",
                "description": "Public Intoxication; Being in a public place while intoxicated",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-21-4-1",
                "title": "Disregarding Traffic Signal",
                "description": "Disregarding Traffic Signal; Failure to obey traffic control signals",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "35-45-4-1",
                "title": "Resisting Law Enforcement",
                "description": "Resisting Law Enforcement; Forcibly resisting or interfering with law enforcement",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-48-4-8.3",
                "title": "Possession of Cocaine",
                "description": "Possession of Cocaine; Knowingly or intentionally possessing cocaine",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "9-21-5-1",
                "title": "Unsafe Speed",
                "description": "Unsafe Speed; Driving at speed greater than reasonable and prudent",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "35-42-3-2",
                "title": "Kidnapping",
                "description": "Kidnapping; Removing another person from one place to another by force or fraud",
                "classification_type": "felony",
                "classification_level": "3",
                "full_classification": "Level 3 Felony"
            }
        ]
        
        # Add IDs and timestamps to each code
        for code in sample_codes:
            code['id'] = str(uuid.uuid4())
            code['created_at'] = datetime.now(timezone.utc)
        
        await db.ic_codes.insert_many(sample_codes)
        print(f"Inserted {len(sample_codes)} sample IC codes")

# Search endpoint with fuzzy matching
@api_router.get("/search", response_model=List[ICCode])
async def search_codes(
    q: str = Query(..., description="Search term"),
    limit: int = Query(20, description="Maximum number of results")
):
    if not q or len(q.strip()) < 1:
        raise HTTPException(status_code=400, detail="Search term must be at least 1 character")
    
    # Record search in history
    search_history = SearchHistory(search_term=q)
    await db.search_history.insert_one(search_history.dict())
    
    # Create search regex for partial matching
    search_term = q.strip()
    regex_pattern = re.compile(re.escape(search_term), re.IGNORECASE)
    
    # Search in both ic_code, title, and description fields
    query = {
        "$or": [
            {"ic_code": {"$regex": regex_pattern}},
            {"title": {"$regex": regex_pattern}},
            {"description": {"$regex": regex_pattern}}
        ]
    }
    
    # Execute search
    cursor = db.ic_codes.find(query).limit(limit)
    results = await cursor.to_list(length=limit)
    
    return [ICCode(**result) for result in results]

# Get all codes
@api_router.get("/codes", response_model=List[ICCode])
async def get_all_codes(
    limit: int = Query(50, description="Maximum number of results"),
    offset: int = Query(0, description="Number of results to skip")
):
    cursor = db.ic_codes.find().skip(offset).limit(limit)
    results = await cursor.to_list(length=limit)
    return [ICCode(**result) for result in results]

# Get specific code by ID
@api_router.get("/codes/{code_id}", response_model=ICCode)
async def get_code(code_id: str):
    result = await db.ic_codes.find_one({"id": code_id})
    if not result:
        raise HTTPException(status_code=404, detail="IC Code not found")
    return ICCode(**result)

# Favorites management
@api_router.post("/favorites", response_model=Favorite)
async def add_favorite(favorite_data: FavoriteCreate):
    # Get the IC code details
    ic_code = await db.ic_codes.find_one({"id": favorite_data.ic_code_id})
    if not ic_code:
        raise HTTPException(status_code=404, detail="IC Code not found")
    
    # Check if already favorited
    existing = await db.favorites.find_one({"ic_code_id": favorite_data.ic_code_id})
    if existing:
        return Favorite(**existing)
    
    # Create favorite
    favorite = Favorite(
        ic_code_id=favorite_data.ic_code_id,
        ic_code=ic_code["ic_code"],
        title=ic_code["title"],
        description=ic_code["description"],
        full_classification=ic_code["full_classification"]
    )
    
    await db.favorites.insert_one(favorite.dict())
    return favorite

@api_router.get("/favorites", response_model=List[Favorite])
async def get_favorites():
    cursor = db.favorites.find().sort("created_at", -1)
    results = await cursor.to_list(length=100)
    return [Favorite(**result) for result in results]

@api_router.delete("/favorites/{favorite_id}")
async def remove_favorite(favorite_id: str):
    result = await db.favorites.delete_one({"id": favorite_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Favorite not found")
    return {"message": "Favorite removed"}

# Search history
@api_router.get("/history", response_model=List[SearchHistory])
async def get_search_history(limit: int = Query(50, description="Number of recent searches")):
    cursor = db.search_history.find().sort("timestamp", -1).limit(limit)
    results = await cursor.to_list(length=limit)
    return [SearchHistory(**result) for result in results]

@api_router.delete("/history")
async def clear_search_history():
    await db.search_history.delete_many({})
    return {"message": "Search history cleared"}

# Export functionality
@api_router.get("/export/favorites")
async def export_favorites():
    cursor = db.favorites.find().sort("created_at", -1)
    results = await cursor.to_list(length=1000)
    
    export_data = []
    for fav in results:
        export_data.append({
            "IC Code": fav["ic_code"],
            "Title": fav["title"],
            "Description": fav["description"],
            "Classification": fav["full_classification"],
            "Date Added": fav["created_at"].strftime("%Y-%m-%d %H:%M:%S")
        })
    
    return {
        "data": export_data,
        "total_count": len(export_data),
        "exported_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    }

@api_router.get("/export/search-history")
async def export_search_history():
    cursor = db.search_history.find().sort("timestamp", -1)
    results = await cursor.to_list(length=1000)
    
    export_data = []
    for search in results:
        export_data.append({
            "Search Term": search["search_term"],
            "Timestamp": search["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        })
    
    return {
        "data": export_data,
        "total_count": len(export_data),
        "exported_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    }

# Health check
@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc)}

# Include router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)