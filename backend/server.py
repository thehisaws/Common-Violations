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
        # Comprehensive IC Codes from all uploaded sources (PDF, images, and Excel file)
        sample_codes = [
            # New IC Codes from Excel File
            {
                "ic_code": "9-21-5-2",
                "title": "Speeding (Exceeding Posted Limit)",
                "description": "Exceeding the posted speed limit on roadways",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-5-11",
                "title": "Speeding in a Work Zone",
                "description": "Speeding in a designated work zone where workers are present",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-30-5-1(a)",
                "title": "Operating While Intoxicated (OWI) - BAC ≥ .08 < .15",
                "description": "Operating a vehicle with blood alcohol content (BAC) of .08 or higher, but less than .15",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-30-5-1(b)",
                "title": "Operating While Intoxicated (OWI) - BAC ≥ .15 or Aggravators",
                "description": "Operating a vehicle with BAC of .15 or higher, or with aggravating circumstances",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-21-8-52",
                "title": "Reckless Driving",
                "description": "Driving in a manner that demonstrates disregard for safety of persons or property",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-21-8-55",
                "title": "Aggressive Driving",
                "description": "Driving in a manner that endangers or inconveniences other drivers",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-26-1-1.1",
                "title": "Leaving Scene of Accident (No Injury)",
                "description": "Leaving the scene of an accident without providing information when no injuries occurred",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "9-26-1-1.2",
                "title": "Leaving Scene of Accident (Injury/Death)",
                "description": "Leaving the scene of an accident without providing information when injuries or death occurred",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "9-24-19-2",
                "title": "Driving While License Suspended",
                "description": "Operating a vehicle while driver's license is suspended or revoked",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-24-1-1",
                "title": "Driving Without a License",
                "description": "Operating a vehicle without a valid driver's license",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-21-12-1",
                "title": "Passing a Stopped School Bus",
                "description": "Passing a stopped school bus that has its stop arm extended",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-21-8-29",
                "title": "Failure to Yield Right-of-Way",
                "description": "Failing to yield right-of-way to another vehicle or pedestrian",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-3-7",
                "title": "Running a Red Light",
                "description": "Driving through a red traffic light",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-32",
                "title": "Failure to Stop at a Stop Sign",
                "description": "Failing to stop at a stop sign before proceeding",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-24",
                "title": "Improper Lane Change or Unsafe Movement",
                "description": "Making an improper lane change or unsafe driving maneuver",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-25",
                "title": "Failure to Signal Turn/Lane Change",
                "description": "Failing to signal a turn or lane change when required",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-14",
                "title": "Following Too Closely (Tailgating)",
                "description": "Following another vehicle too closely for safe operation",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-6",
                "title": "Improper Passing in No-Passing Zone",
                "description": "Passing in a no-passing zone or improperly passing another vehicle",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-59",
                "title": "Texting or Electronic Device Use",
                "description": "Using a handheld electronic device while driving",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-30-15-3",
                "title": "Open Container in Motor Vehicle",
                "description": "Having an open container of alcohol in a motor vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-30-5-1(c)",
                "title": "OWI - Controlled Substances",
                "description": "Operating a vehicle while under the influence of controlled substances",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-19-11-2",
                "title": "Child Restraint Violations",
                "description": "Failing to properly secure a child in appropriate child restraint device",
                "classification_type": "infraction",
                "classification_level": "D",
                "full_classification": "Class D Infraction"
            },
            {
                "ic_code": "9-19-10-2",
                "title": "Seat Belt Violations",
                "description": "Failing to wear a seat belt while operating or riding in motor vehicle",
                "classification_type": "infraction",
                "classification_level": "D",
                "full_classification": "Class D Infraction"
            },
            {
                "ic_code": "9-25-8-2",
                "title": "Operating Uninsured Vehicle",
                "description": "Operating a vehicle without required insurance coverage",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-18.1-2-10",
                "title": "Expired Registration/Plates",
                "description": "Operating a vehicle with expired registration or license plates",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-18.1-4-4",
                "title": "Improper Display of Plate",
                "description": "Improperly displaying license plates on a vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-4",
                "title": "Equipment Violation (Lights, Brakes)",
                "description": "Operating vehicle with faulty equipment such as malfunctioning lights or brakes",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-26-2-1",
                "title": "Failure to Report Accident",
                "description": "Failing to report a motor vehicle accident as required by law",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "9-21-8-38",
                "title": "Wrong Way Driving",
                "description": "Driving on a roadway in the wrong direction",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-1",
                "title": "Failure to Obey Officer Directing Traffic",
                "description": "Failing to obey police officer's instructions while directing traffic",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "35-44.1-3-1",
                "title": "Fleeing or Resisting Law Enforcement in Vehicle",
                "description": "Attempting to elude law enforcement while operating a vehicle",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "9-21-8-22",
                "title": "Illegal U-Turn",
                "description": "Making an illegal U-turn at intersection or prohibited area",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-35",
                "title": "Failure to Yield to Emergency Vehicles",
                "description": "Failing to yield right-of-way to emergency vehicles with lights and siren",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-7-1",
                "title": "Obstructed View (Overloaded Vehicle)",
                "description": "Operating an overloaded vehicle that obstructs driver's view",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-20-4-1",
                "title": "Oversize/Overweight Vehicle Violation",
                "description": "Operating oversized or overweight vehicle without necessary permits",
                "classification_type": "civil_penalty",
                "classification_level": "N/A",
                "full_classification": "Civil Penalty"
            },
            {
                "ic_code": "9-21-8-31",
                "title": "Ignoring Temporary Traffic Control Devices",
                "description": "Ignoring temporary traffic control devices such as cones or detour signs",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-18.1-12-2",
                "title": "False/Fraudulent Registration",
                "description": "Registering a vehicle using false or fraudulent information",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "9-24-6-1",
                "title": "CDL Violation (No Proper Class/Endorsement)",
                "description": "Operating commercial motor vehicle without proper class of license or endorsements",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-25-8-3",
                "title": "Failure to Present Insurance to Officer",
                "description": "Failing to provide proof of insurance to law enforcement officer upon request",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-18",
                "title": "Headlight/Taillight Violations",
                "description": "Operating a vehicle with malfunctioning headlights or taillights",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-18.1-4-11",
                "title": "Driving with Suspended Plates",
                "description": "Operating a vehicle with suspended license plates",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-25-8-4",
                "title": "Uninsured Vehicle in an Accident",
                "description": "Being involved in an accident while operating an uninsured vehicle",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-19-14-5",
                "title": "Illegal Lights (Red/Blue on Non-Emergency)",
                "description": "Using red or blue lights on a non-emergency vehicle",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-39",
                "title": "Railroad Crossing Violation",
                "description": "Failing to obey the rules at a railroad crossing",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-16-2",
                "title": "Illegal Parking in Handicap/Fire Lane",
                "description": "Parking illegally in handicap parking space or fire lane",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-6-1",
                "title": "Street Racing or Speed Contest",
                "description": "Engaging in street racing or speed contests on public roadways",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "9-21-8-45",
                "title": "Unsecured Load or Debris on Roadway",
                "description": "Transporting unsecured loads or allowing debris on roadway",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-18.1-10-15",
                "title": "Improper Use of Dealer Plates",
                "description": "Improperly using dealer license plates on unauthorized vehicles",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            
            # Previous codes from images (keeping key ones to avoid duplication)
            {
                "ic_code": "9-21-5-51",
                "title": "Failure to Dim Headlights",
                "description": "Failure to dim headlights when approaching other vehicles",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-6",
                "title": "Brake Lights Required",
                "description": "Brake lights required on motor vehicles for safe operation",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-7-2",
                "title": "Failure to Use Headlights When Required",
                "description": "Failure to use headlights when required by law or conditions",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-3",
                "title": "No or Improper Headlights",
                "description": "No or improper headlights on motor vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "14-16-1-20",
                "title": "Operation of ATV on Roadway",
                "description": "Operation of ATV on roadway where prohibited",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "14-16-1-21(a)",
                "title": "ATV Light Violation",
                "description": "ATV headlight and taillight violation (must have lights between sunset and sunrise)",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "35-45-3-2",
                "title": "Littering",
                "description": "Littering on public or private property",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            
            # Criminal Offenses from PDF
            {
                "ic_code": "35-42-2-1",
                "title": "Battery",
                "description": "Battery offense against another person",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-43-5-4",
                "title": "Fraud",
                "description": "Fraud criminal offense involving deception for financial gain",
                "classification_type": "varying",
                "classification_level": "A-5",
                "full_classification": "Class A Misdemeanor to Level 5 Felony"
            },
            {
                "ic_code": "35-44.1-4-10",
                "title": "Drone Obstruction of Emergency Personnel",
                "description": "Using drone to obstruct or interfere with law enforcement, firefighters, or emergency personnel",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-43-4-2.1",
                "title": "Organized Theft",
                "description": "Organized theft criminal offense involving retail theft schemes",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-45-4-8",
                "title": "Distribution of Intimate Image",
                "description": "Distribution of intimate image without consent",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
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