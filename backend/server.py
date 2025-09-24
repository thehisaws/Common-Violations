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
        # Comprehensive IC Codes from uploaded images and PDF document
        sample_codes = [
            # Traffic Speed and Basic Violations
            {
                "ic_code": "9-21-5-3",
                "title": "Exceeding Maximum Speed Limits",
                "description": "Exceeding maximum speed limits on highways and roads",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-5-51",
                "title": "Failure to Dim Headlights",
                "description": "Failure to dim headlights when approaching other vehicles",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-6-1",
                "title": "Speed Contests",
                "description": "Speed contests or racing on public highways",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            
            # Traffic Control Device Violations
            {
                "ic_code": "9-21-8-32",
                "title": "Disregarding Stop Sign",
                "description": "Disregarding stop sign at intersection",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-1",
                "title": "Disregarding Police Officer Directing Traffic",
                "description": "Disregarding police officer directing traffic",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-41",
                "title": "Disregarding Traffic Control Device",
                "description": "Disregarding traffic control device or signal",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-3-7",
                "title": "Disregarding Automatic Signal",
                "description": "Disregarding automatic traffic signal",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-3-8",
                "title": "Disregarding Flashing Signal",
                "description": "Disregarding flashing traffic signal",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-4-16",
                "title": "Disregarding Stop Sign at Railroad Crossing",
                "description": "Disregarding stop sign at railroad crossing",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            
            # License and Registration Violations
            {
                "ic_code": "9-24-7-4",
                "title": "Learner's Permit Violations",
                "description": "Learner's permit violations and operating restrictions",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-24-13-3",
                "title": "No Driver's License in Possession/Failure to Display",
                "description": "No driver's license in possession or failure to display when requested",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-18-2-26",
                "title": "Improper Display of Registration Plate",
                "description": "Improper display of registration plate on vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-18-2-21",
                "title": "Failure to Sign, Carry, or Display Registration Certificate",
                "description": "Failure to sign, carry, or display registration certificate",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-18-2-7",
                "title": "Expired License Plates",
                "description": "Expired license plates on motor vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-18-2-27",
                "title": "False or Fictitious Registration",
                "description": "False or fictitious registration on motor vehicle",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            
            # School Bus Violations
            {
                "ic_code": "20-9.1-5-11",
                "title": "School Bus: Failure to Stop at Railroad Crossing",
                "description": "School bus failure to stop at railroad crossing",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "20-9.1-5-14",
                "title": "School Bus: Failure to Use Stop Arm When Loading/Unloading",
                "description": "School bus failure to use stop arm when loading or unloading students",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "20-9.1-5-15",
                "title": "School Bus: Failure to Use Red Flashing Lights Upon Stop",
                "description": "School bus failure to use red flashing lights upon stop",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-12-1",
                "title": "Passing While a School Bus is Loading/Unloading",
                "description": "Passing while a school bus is loading or unloading students",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-21-12-5",
                "title": "Failure of Certain Vehicles to Stop at Railroad Crossings",
                "description": "Failure of certain vehicles to stop at railroad crossings",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            
            # Passing and Lane Violations
            {
                "ic_code": "9-21-8-7",
                "title": "Passing Improperly",
                "description": "Passing improperly, vehicles proceeding in opposite directions or on the left",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-6",
                "title": "Passing Improperly on the Right",
                "description": "Passing improperly on the right side",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-4-18",
                "title": "Passing in Violation of Signs or Markings",
                "description": "Passing in violation of signs or road markings",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-5",
                "title": "Speeding Up or Refusing to Allow Vehicle to Pass",
                "description": "Speeding up or refusing to allow vehicle to pass",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-23",
                "title": "Unsafe Start",
                "description": "Unsafe start from parked or stopped position",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-24",
                "title": "Unsafe Movement or Failure to Signal Turn",
                "description": "Unsafe movement from lane to lane, slowing, or failure to signal turn",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-9",
                "title": "Wrong Way on One-Way Street",
                "description": "Wrong way on one-way street",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-2",
                "title": "Driving Left of Center When Not Permitted",
                "description": "Driving left of center when not permitted",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-14",
                "title": "Following Too Closely",
                "description": "Following too closely behind another vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            
            # Right of Way and Intersection Violations
            {
                "ic_code": "9-21-8-22",
                "title": "Illegal U-Turn",
                "description": "Illegal U-turn at intersection or prohibited area",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-29",
                "title": "Failure to Yield at Unmarked Intersection",
                "description": "Failure to yield at unmarked intersection",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-31",
                "title": "Failure to Yield at Through Highway",
                "description": "Failure to yield at through highway or main road",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-37",
                "title": "Failure to Drive with Due Care When Pedestrians Present",
                "description": "Failure to drive with due care when pedestrians are present",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-35",
                "title": "Failure to Yield to Emergency Vehicle",
                "description": "Failure to yield to emergency vehicle with lights and siren",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-13-2",
                "title": "Failure to Yield or Driving Between Funeral Procession",
                "description": "Failure to yield or driving between funeral procession vehicles",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-39",
                "title": "Disregarding Railroad Signal Indicating Approaching Train",
                "description": "Disregarding railroad signal indicating approaching train",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            
            # Parking Violations
            {
                "ic_code": "9-21-16-5.5",
                "title": "Parking in Reserved Disabled Spaces or Fire Lanes",
                "description": "Parking in reserved disabled spaces or fire lanes",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "5-16-9-5",
                "title": "Parking in Violation of Handicapped Parking Laws",
                "description": "Parking in violation of handicapped parking laws",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            
            # Vehicle Equipment - Lights and Safety
            {
                "ic_code": "9-19-6-6",
                "title": "Brake Lights Required",
                "description": "Brake lights required on motor vehicles",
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
                "ic_code": "9-19-6-4",
                "title": "No or Improper Taillights or License Plate Light",
                "description": "No or improper taillights or license plate light",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-7-3",
                "title": "Failure to Maintain Required Lamps or Reflectors",
                "description": "Failure to maintain required lamps or reflectors",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-7",
                "title": "Failure to Have Clearance Markers, Lamps, or Reflectors",
                "description": "Failure to have clearance markers, lamps, or reflectors on certain vehicles",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-18",
                "title": "Back-Up Lights Violation",
                "description": "Back-up lights violation or improper use",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-13",
                "title": "Improper Use of Spotlight",
                "description": "Improper use of spotlight on motor vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-14",
                "title": "Improper Use of Fog Lights",
                "description": "Improper use of fog lights when not permitted",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            
            # Vehicle Equipment - Other Safety Equipment
            {
                "ic_code": "9-20-9-8",
                "title": "Safety Chain or Towing Device Violation",
                "description": "Safety chain or towing device violation",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-12-1",
                "title": "Rearview Mirror Violation",
                "description": "Rearview mirror violation or obstruction",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-8-2",
                "title": "Muffler Violation",
                "description": "Muffler violation or excessive noise",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-3-9",
                "title": "Inadequate Brakes",
                "description": "Inadequate brakes on motor vehicle",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-19-19-2",
                "title": "No Windshield",
                "description": "No windshield on motor vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-19-3",
                "title": "Obstruction of Windshield",
                "description": "Obstruction of windshield affecting driver vision",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-19-6",
                "title": "No Windshield Wipers",
                "description": "No windshield wipers on motor vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-19-4",
                "title": "Tinted Window Violation",
                "description": "Tinted window violation exceeding legal limits",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-4-1",
                "title": "No Bumper(s)",
                "description": "No bumper or improper bumper on motor vehicle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-12-7-7",
                "title": "No Flag or Red Light for Projecting Load",
                "description": "No flag or red light for projecting load (four feet or more)",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            
            # Motorcycle and Bicycle Violations
            {
                "ic_code": "9-21-11-12",
                "title": "Motorized Bicycle Violations",
                "description": "Operating motorized bicycle under age 15, without ID card, on interstate/sidewalk, or over 25 mph",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-11-13",
                "title": "Motorized Bicycle Safety Gear Violation",
                "description": "Motorized bicycle operator or passenger under 18 years old without headgear or eye protection",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-24-1-5",
                "title": "Operating Motorcycle Without Proper License",
                "description": "Operating a motorcycle without motorcycle endorsement or regular operator's license",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-10-1",
                "title": "More Than One Passenger on a Motorcycle",
                "description": "More than one passenger on a motorcycle",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-27",
                "title": "Violation of Signal Devices",
                "description": "Violation of signal devices or improper signaling",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            
            # ATV (All-Terrain Vehicle) Violations
            {
                "ic_code": "14-16-1-20",
                "title": "Operation of ATV on Roadway",
                "description": "Operation of ATV on roadway where prohibited",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "14-16-1-20(b)",
                "title": "Operation of ATV by Minor Without Supervision",
                "description": "Operation of ATV by individual under 14 years of age without immediate supervision on road",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "14-16-1-23(a)(8)",
                "title": "Operating ATV Without Landowner Consent",
                "description": "Operating ATV on property without landowner consent",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "14-16-1-23(a)(12)",
                "title": "Operating ATV on Railroad Track",
                "description": "Operating ATV on railroad track or railroad right-of-way",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "14-16-1-27",
                "title": "Operating ATV on Public Property",
                "description": "Operating ATV on public property where prohibited",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "14-16-1-21(a)",
                "title": "ATV Light Violation",
                "description": "ATV headlight and taillight violation (must have one of each illuminated between sunset and sunrise)",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "14-16-1-8",
                "title": "Failure to Register Off-Road Vehicle",
                "description": "Failure to register off-road vehicle or ATV",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "14-16-1-09",
                "title": "Failure to Carry ATV Certificate",
                "description": "Failure to carry ATV certificate of registration",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "14-16-1-11",
                "title": "No Registration Decals on ATV",
                "description": "No registration decals or expired registration on ATV",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            
            # Other Traffic Violations
            {
                "ic_code": "9-21-17-16",
                "title": "Hitchhiking on Roadway",
                "description": "Hitchhiking on roadway or soliciting rides",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-7-1",
                "title": "Unsafe Vehicle",
                "description": "Unsafe vehicle condition or equipment failure",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "35-45-3-2",
                "title": "Littering",
                "description": "Littering on public or private property",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            
            # Previously included codes from PDF
            {
                "ic_code": "9-21-8-59",
                "title": "Texting While Driving",
                "description": "Texting while driving prohibition",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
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
                "ic_code": "35-43-5-4",
                "title": "Fraud",
                "description": "Fraud criminal offense",
                "classification_type": "varying",
                "classification_level": "A-5",
                "full_classification": "Class A Misdemeanor to Level 5 Felony"
            },
            {
                "ic_code": "35-44.1-4-10",
                "title": "Drone Obstruction of Emergency Personnel",
                "description": "Drone used to obstruct or interfere with law enforcement, firefighters, or emergency personnel",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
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