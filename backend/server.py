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
        sample_codes = [
            # Traffic Violations - Comprehensive list including your example
            {
                "ic_code": "9-19-6-6",
                "title": "Brake Lights Required",
                "description": "Brake lights required; Vehicle must have functioning brake lights to signal stopping",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-5-2",
                "title": "Maximum Speed Limits",
                "description": "Maximum speed limits; Violation of posted speed limits on highways and roads",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-5-1",
                "title": "Unsafe Speed", 
                "description": "Unsafe speed; Driving at speed greater than reasonable and prudent under conditions",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-59",
                "title": "Texting While Driving",
                "description": "Texting while driving; Using telecommunications device for text messaging while operating motor vehicle",
                "classification_type": "infraction", 
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-4-1",
                "title": "Disregarding Traffic Signal",
                "description": "Disregarding traffic signal; Failure to obey traffic control signals, stop signs, or yield signs",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-3-7",
                "title": "Following Too Closely",
                "description": "Following too closely; Following another vehicle more closely than reasonable and prudent",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-30-10-16",
                "title": "OWI While Suspended",
                "description": "Operating while intoxicated with suspended license; Driving while privileges are suspended for prior OWI",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-18.1-14-11", 
                "title": "Off-Road Vehicle Helmet Requirement",
                "description": "Off-road vehicle helmet requirement; Minors must wear safety helmets when operating off-road vehicles",
                "classification_type": "infraction",
                "classification_level": "C", 
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-24-7-4",
                "title": "Learner's Permit Operating Privileges",
                "description": "Learner's permit operating privileges; Restrictions and requirements for learner's permit holders",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-26-2-4",
                "title": "Accident on Private Property",
                "description": "Accident applicability on private property; Requirements for reporting accidents on private property",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            
            # Vehicle Equipment and Lighting
            {
                "ic_code": "9-19-6-1",
                "title": "Headlights Required",
                "description": "Headlights required; Vehicle must have functioning headlights during specified conditions",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-2",
                "title": "Tail Lights Required", 
                "description": "Tail lights required; Vehicle must have functioning tail lights for visibility",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-3",
                "title": "Turn Signal Lights",
                "description": "Turn signal lights required; Vehicle must have functioning turn signal indicator lights",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-5",
                "title": "Stop Lights Required",
                "description": "Stop lights required; Vehicle must display stop lights when braking",
                "classification_type": "infraction", 
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            
            # Criminal Offenses - Violent Crimes
            {
                "ic_code": "35-42-1-1",
                "title": "Murder",
                "description": "Murder; Knowingly or intentionally killing another human being",
                "classification_type": "felony",
                "classification_level": "Murder",
                "full_classification": "Murder (45 years to life)"
            },
            {
                "ic_code": "35-42-1-5",
                "title": "Reckless Homicide",
                "description": "Reckless homicide; Recklessly killing another human being through dangerous conduct",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-42-2-1",
                "title": "Battery",
                "description": "Battery; Knowingly or intentionally touching another person in rude, insolent, or angry manner",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-42-4-1",
                "title": "Rape",
                "description": "Rape; Sexual intercourse with another person without consent", 
                "classification_type": "felony",
                "classification_level": "3",
                "full_classification": "Level 3 Felony"
            },
            {
                "ic_code": "35-42-4-3",
                "title": "Child Molesting",
                "description": "Child molesting; Sexual conduct with child under 14 years of age",
                "classification_type": "felony", 
                "classification_level": "3",
                "full_classification": "Level 3 Felony"
            },
            {
                "ic_code": "35-42-4-6",
                "title": "Child Solicitation",
                "description": "Child solicitation; Soliciting child under 14 to engage in sexual conduct",
                "classification_type": "felony",
                "classification_level": "4", 
                "full_classification": "Level 4 Felony"
            },
            {
                "ic_code": "35-42-4-8",
                "title": "Sexual Battery",
                "description": "Sexual battery; Touching another person's intimate parts without consent",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-42-3-2",
                "title": "Kidnapping", 
                "description": "Kidnapping; Removing another person by force, threat, fraud, or deception",
                "classification_type": "felony",
                "classification_level": "3", 
                "full_classification": "Level 3 Felony"
            },
            {
                "ic_code": "35-42-5-1",
                "title": "Robbery",
                "description": "Robbery; Taking property from another person by force, threat, or intimidation",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            
            # Property Crimes
            {
                "ic_code": "35-43-4-2",
                "title": "Theft",
                "description": "Theft; Knowingly or intentionally exerting unauthorized control over another's property",
                "classification_type": "varying",
                "classification_level": "A-6",
                "full_classification": "Class A Misdemeanor to Level 6 Felony (by value)"
            },
            {
                "ic_code": "35-43-2-1",
                "title": "Burglary", 
                "description": "Burglary; Breaking and entering dwelling, building, or structure with intent to commit felony",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-43-1-1",
                "title": "Arson",
                "description": "Arson; Knowingly or intentionally damaging property by fire or explosion",
                "classification_type": "felony",
                "classification_level": "4", 
                "full_classification": "Level 4 Felony"
            },
            {
                "ic_code": "35-43-1-2",
                "title": "Criminal Mischief",
                "description": "Criminal mischief; Knowingly or intentionally damaging another person's property",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-43-2-2", 
                "title": "Criminal Trespass",
                "description": "Criminal trespass; Knowingly or intentionally entering property of another without permission",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-43-4-2.1",
                "title": "Organized Theft", 
                "description": "Organized theft; Committing theft as part of organized retail theft scheme",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Drug Offenses
            {
                "ic_code": "35-48-4-6",
                "title": "Possession of Cocaine",
                "description": "Possession of cocaine or narcotic drug; Knowingly or intentionally possessing cocaine",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-48-4-6.1",
                "title": "Possession of Methamphetamine",
                "description": "Possession of methamphetamine; Knowingly or intentionally possessing methamphetamine", 
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-48-4-11",
                "title": "Possession of Marijuana",
                "description": "Possession of marijuana; Knowingly or intentionally possessing marijuana, hash oil, or hashish",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-48-4-1",
                "title": "Dealing in Cocaine",
                "description": "Dealing in cocaine or narcotics; Manufacturing, delivering, financing, or dealing cocaine",
                "classification_type": "felony", 
                "classification_level": "2",
                "full_classification": "Level 2 Felony"
            },
            {
                "ic_code": "35-48-4-1.1",
                "title": "Dealing in Methamphetamine",
                "description": "Dealing in methamphetamine; Manufacturing, delivering, or financing methamphetamine",
                "classification_type": "felony",
                "classification_level": "2", 
                "full_classification": "Level 2 Felony"
            },
            {
                "ic_code": "35-48-4-8.3",
                "title": "Possession of Paraphernalia",
                "description": "Possession of paraphernalia; Knowingly or intentionally possessing drug paraphernalia",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "35-48-4-18",
                "title": "Xylazine Offense",
                "description": "Xylazine related offense; Unlawful possession or distribution of xylazine substance",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Public Order Offenses 
            {
                "ic_code": "35-44.1-3-1",
                "title": "Resisting Law Enforcement",
                "description": "Resisting law enforcement; Forcibly resisting, obstructing, or interfering with law enforcement officer",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-45-2-1",
                "title": "Intimidation",
                "description": "Intimidation; Communicating threat with intent to place another person in fear",
                "classification_type": "misdemeanor",
                "classification_level": "A", 
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-45-1-3",
                "title": "Disorderly Conduct", 
                "description": "Disorderly conduct; Engaging in fighting, tumultuous conduct, or making unreasonable noise",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-44.1-2-3",
                "title": "False Reporting",
                "description": "False reporting or informing; Making false report to law enforcement agency",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-46-1-4",
                "title": "Public Intoxication", 
                "description": "Public intoxication; Appearing in public place in state of intoxication",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            
            # Weapons Offenses
            {
                "ic_code": "35-47-2-1.5",
                "title": "Unlawful Carrying of Handgun",
                "description": "Unlawful carrying of handgun; Carrying handgun without proper license to carry",
                "classification_type": "misdemeanor", 
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-47-4-5",
                "title": "Possession of Firearm by Felon",
                "description": "Possession of firearm by serious violent felon; Prohibited person possessing firearm",
                "classification_type": "felony",
                "classification_level": "4",
                "full_classification": "Level 4 Felony"
            },
            {
                "ic_code": "35-47-4-3",
                "title": "Pointing Firearm",
                "description": "Pointing firearm at another; Knowingly pointing loaded or unloaded firearm at another person",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-47-10-5",
                "title": "Dangerous Possession of Firearm",
                "description": "Dangerous possession of firearm; Minor or other prohibited person possessing firearm",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Fraud and Deception
            {
                "ic_code": "35-43-5-4",
                "title": "Fraud",
                "description": "Fraud; Knowingly or intentionally obtaining property by deception or false pretenses",
                "classification_type": "varying",
                "classification_level": "A-5",
                "full_classification": "Class A Misdemeanor to Level 5 Felony (by value)"
            },
            {
                "ic_code": "35-43-5-2",
                "title": "Forgery", 
                "description": "Forgery; Making, completing, altering written instrument with intent to defraud",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Sexual and Privacy Offenses
            {
                "ic_code": "35-45-4-5",
                "title": "Voyeurism or Peeping",
                "description": "Voyeurism or peeping; Knowingly or intentionally peeping on another person without consent",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-45-4-8",
                "title": "Distribution of Intimate Image",
                "description": "Distribution of intimate image; Distributing intimate images without consent",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-45-10-5",
                "title": "Stalking",
                "description": "Stalking; Engaging in course of conduct that would cause reasonable person to fear",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            
            # Technology and Modern Offenses
            {
                "ic_code": "35-44.1-4-10",
                "title": "Drone Obstruction",
                "description": "Drone used to obstruct law enforcement; Using drone to interfere with law enforcement, firefighters, or emergency personnel",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            
            # Other Important Offenses
            {
                "ic_code": "35-46-3-12",
                "title": "Cruelty to Animal",
                "description": "Cruelty to animal; Knowingly or intentionally injuring, disabling, or killing vertebrate animal",
                "classification_type": "misdemeanor", 
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-45-4-1",
                "title": "Public Indecency",
                "description": "Public indecency; Engaging in sexual conduct, appearing nude, or fondling genitals in public place",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "35-44.1-3-6",
                "title": "Trafficking with Inmate",
                "description": "Trafficking with inmate; Providing prohibited items to person confined in penal facility",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-46-6-2",
                "title": "Inhalants Offense",
                "description": "Inhalants offense; Unlawful sale, distribution, or use of inhalant substances",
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