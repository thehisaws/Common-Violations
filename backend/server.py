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
    # Clear existing data and repopulate with comprehensive dataset
    await db.ic_codes.delete_many({})
    existing_count = 0
    if existing_count == 0:
        # Insert sample IC codes
        # IC Codes from the uploaded PDF document only
        sample_codes = [
            # Traffic and Vehicle Codes from PDF
            {
                "ic_code": "9-13-2-48",
                "title": "Driver's License Definitions",
                "description": "Driver's license definitions and requirements",
                "classification_type": "regulation",
                "classification_level": "N/A",
                "full_classification": "Administrative Regulation"
            },
            {
                "ic_code": "9-13-2-103.4",
                "title": "Mobile Credential Definitions",
                "description": "Mobile credential definitions for digital licenses",
                "classification_type": "regulation",
                "classification_level": "N/A", 
                "full_classification": "Administrative Regulation"
            },
            {
                "ic_code": "9-13-2-177.3",
                "title": "Telecommunications Device Definitions",
                "description": "Telecommunications device definitions for driving laws",
                "classification_type": "regulation",
                "classification_level": "N/A",
                "full_classification": "Administrative Regulation"
            },
            {
                "ic_code": "9-18.1-13-3",
                "title": "Commercial Vehicle Registration",
                "description": "Commercial vehicle registration requirements",
                "classification_type": "regulation",
                "classification_level": "N/A",
                "full_classification": "Administrative Regulation"
            },
            {
                "ic_code": "9-18.1-14-11",
                "title": "Off-Road Vehicle Helmet Requirement",
                "description": "Off-road vehicle - Minors must wear helmets",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-6",
                "title": "Brake Lights Required",
                "description": "Brake lights required on motor vehicles",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-20-1-3",
                "title": "Local Authority Restrictions",
                "description": "Local and state authorities may impose restrictions",
                "classification_type": "regulation",
                "classification_level": "N/A",
                "full_classification": "Administrative Regulation"
            },
            {
                "ic_code": "9-21-8-59",
                "title": "Texting While Driving",
                "description": "Texting while driving prohibition",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-24-7-4",
                "title": "Learner's Permit Operating Privileges",
                "description": "Learner's permit operating privileges and restrictions",
                "classification_type": "regulation",
                "classification_level": "N/A",
                "full_classification": "Administrative Regulation"
            },
            {
                "ic_code": "9-26-2-4",
                "title": "Accident on Private Property",
                "description": "Accident applicability when accident occurs on private property",
                "classification_type": "regulation",
                "classification_level": "N/A",
                "full_classification": "Administrative Regulation"
            },
            {
                "ic_code": "9-30-10-16",
                "title": "OWI While Suspended",
                "description": "OWI - Driving while privileges are suspended",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            
            # Criminal Offenses from PDF
            {
                "ic_code": "35-31.5-2-1.7",
                "title": "Abusive Head Trauma Definitions",
                "description": "Abusive head trauma definitions for criminal cases",
                "classification_type": "definition",
                "classification_level": "N/A",
                "full_classification": "Legal Definition"
            },
            {
                "ic_code": "35-31.5-2-105.5",
                "title": "Drug Crime Definitions",
                "description": "Drug crime definitions for criminal prosecutions",
                "classification_type": "definition",
                "classification_level": "N/A",
                "full_classification": "Legal Definition"
            },
            {
                "ic_code": "35-41-3-2",
                "title": "Use of Force to Protect Person or Property",
                "description": "Use of force to protect person or property",
                "classification_type": "defense",
                "classification_level": "N/A",
                "full_classification": "Legal Defense Provision"
            },
            {
                "ic_code": "35-42-2-1",
                "title": "Battery",
                "description": "Battery offense against another person",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-43-1-2",
                "title": "Criminal Mischief",
                "description": "Criminal mischief - damage to property",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-43-2-2",
                "title": "Criminal Trespass",
                "description": "Criminal trespass on another's property",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-43-4-2.1",
                "title": "Organized Theft",
                "description": "Organized theft criminal offense",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-43-5-4",
                "title": "Fraud",
                "description": "Fraud criminal offense",
                "classification_type": "varying",
                "classification_level": "A-5",
                "full_classification": "Class A Misdemeanor to Level 5 Felony"
            },
            {
                "ic_code": "35-44.1-2-3",
                "title": "False Reporting or Informing",
                "description": "False reporting or informing to authorities",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-44.1-3-1",
                "title": "Resisting Law Enforcement",
                "description": "Resisting law enforcement officer",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-44.1-3-6",
                "title": "Trafficking with Inmate",
                "description": "Trafficking with inmate in correctional facility",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-44.1-4-10",
                "title": "Drone Obstruction of Emergency Personnel",
                "description": "Drone used to obstruct or interfere with law enforcement, firefighters, or emergency personnel",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-45-4-5",
                "title": "Voyeurism or Peeping",
                "description": "Voyeurism or peeping offense",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-45-4-8",
                "title": "Distribution of Intimate Image",
                "description": "Distribution of an intimate image without consent",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-46-6-2",
                "title": "Inhalants Offense",
                "description": "Inhalants related criminal offense",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "35-47-10-5",
                "title": "Dangerous Possession of Firearm",
                "description": "Dangerous possession of firearm offense",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-48-4-18",
                "title": "Xylazine Offense",
                "description": "Xylazine related controlled substance offense",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Alcohol Related Offenses from PDF
            {
                "ic_code": "7.1-5-7-1",
                "title": "Furnishing Alcohol to Minor",
                "description": "Alcohol - Furnishing to minor offense",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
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