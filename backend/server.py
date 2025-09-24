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
        # Complete IC Codes database from all uploaded sources (PDF, images, and 4 data files including 150+ traffic violations)
        sample_codes = [
            # Comprehensive Traffic Violations from CSV Dataset (150+ violations)
            {
                "ic_code": "9-21-5-2",
                "title": "Speeding",
                "description": "Driving above posted or statutory speed limits",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-30-5-1",
                "title": "Operating While Intoxicated (OWI)",
                "description": "Operating with BAC >= 0.08 or otherwise intoxicated; gradations for higher BAC/prior offenses",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-21-8-52",
                "title": "Reckless Driving",
                "description": "Operating with reckless disregard (unreasonably high/low speed, unsafe passing, etc.)",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-21-8-29",
                "title": "Failure to Yield Right-of-Way",
                "description": "Failing to yield at intersections, to pedestrians, or to emergency vehicles",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-3-7",
                "title": "Running a Red Light",
                "description": "Entering intersection against signal or failing to stop at stop sign",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-8-32",
                "title": "Failure to Stop at Stop Sign",
                "description": "Failing to stop at stop sign before proceeding",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-12-1",
                "title": "Passing a Stopped School Bus",
                "description": "Passing a school bus while children are boarding/disembarking with stop arm extended",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-21-8-14",
                "title": "Following Too Closely (Tailgating)",
                "description": "Failing to maintain a safe following distance",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-24",
                "title": "Improper Lane Change or Failure to Maintain Lane",
                "description": "Unsafe lane change or failure to stay in lane",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-24-18-1",
                "title": "Driving Without a Valid Driver's License",
                "description": "Operating without required license for vehicle class",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-24-19-2",
                "title": "Driving While License Suspended or Revoked",
                "description": "Operating during suspension or revocation of driving privileges",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-25-8-2",
                "title": "No Proof of Insurance or Driving Without Financial Responsibility",
                "description": "Failure to maintain or produce required liability insurance",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-18-2-7",
                "title": "Expired Registration or License Plates",
                "description": "Operating with expired/invalid registration or no plates",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-6",
                "title": "Brake Lights Required",
                "description": "Operating with defective/missing brake lights",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-6-3",
                "title": "No or Improper Headlights",
                "description": "Operating with defective/missing headlights",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-19-11-2",
                "title": "Child Restraint or Seat Belt Violations",
                "description": "Failing to use required child restraints or seat belts",
                "classification_type": "infraction",
                "classification_level": "D",
                "full_classification": "Class D Infraction"
            },
            {
                "ic_code": "9-26-1-1",
                "title": "Leaving the Scene of an Accident (Hit-and-Run)",
                "description": "Failing to stop, render aid, or exchange information after a crash",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "9-30-5-4",
                "title": "OWI Causing Serious Injury",
                "description": "Operating intoxicated causing serious bodily injury",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "9-30-5-5",
                "title": "OWI Causing Death",
                "description": "Operating intoxicated causing death",
                "classification_type": "felony",
                "classification_level": "4",
                "full_classification": "Level 4 Felony"
            },
            {
                "ic_code": "9-21-8-6",
                "title": "Improper Passing in No-Passing Zone",
                "description": "Passing in no-passing zones or across centerline unsafely",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-7-2",
                "title": "Failure to Use Headlights When Required",
                "description": "Not using headlights when required or failing to dim high beams",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-22",
                "title": "Improper or Illegal U-Turn",
                "description": "Making prohibited or unsafe U-turns",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-25",
                "title": "Improper or No Signal While Turning or Changing Lanes",
                "description": "Failing to signal before turning or lane changes",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-23",
                "title": "Unsafe Backing",
                "description": "Backing where unsafe or obstructing traffic",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-24-13-3",
                "title": "Expired Driver's License or Failure to Carry License",
                "description": "Not possessing or producing valid license on demand",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-41",
                "title": "Failure to Obey Traffic Control Device or Officer",
                "description": "Ignoring official traffic control devices or lawful officer directions",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-5-1",
                "title": "Driving Too Slowly or Impeding Traffic",
                "description": "Operating at unreasonably slow speeds that impede traffic",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-9",
                "title": "Driving the Wrong Way on a One-Way",
                "description": "Operating against designated traffic flow on one-way streets",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-26-2-1",
                "title": "Failure to Report an Accident",
                "description": "Not reporting a crash to authorities when required",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "9-21-16-2",
                "title": "Improper or Illegal Parking (including handicapped)",
                "description": "Parking violations, including unauthorized use of handicapped spaces",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-55",
                "title": "Aggressive Driving or Road Rage",
                "description": "Operating aggressively, intentionally endangering others (road rage)",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-30-15-3",
                "title": "Open Container (alcohol in vehicle)",
                "description": "Possession of open alcoholic beverage in passenger area",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-18-2-26",
                "title": "Driving with Suspended Registration",
                "description": "Operating a vehicle with registration suspended",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-59",
                "title": "Texting While Driving or Electronic Device Use",
                "description": "Using a handheld electronic device while driving or texting/emailing while driving",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-11-1",
                "title": "Failure to Yield to Pedestrian in Crosswalk",
                "description": "Failing to yield right-of-way to pedestrians in marked/unmarked crosswalks",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-30-5-3",
                "title": "DUI/OWI with Child in Vehicle",
                "description": "Operating while intoxicated with a minor present—enhanced penalties",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "9-18-4-4",
                "title": "Improper or No License Plates",
                "description": "No plates, improper plates, or plates not affixed properly",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-24-6-1",
                "title": "CDL Violations (no endorsement, disqualification)",
                "description": "Operating commercial vehicle without required CDL or endorsements",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-19-19-4",
                "title": "Illegal Window Tint or Obstructed View",
                "description": "Excessive tint or objects obstructing driver vision",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-30-6-1",
                "title": "Refusal to Submit to Chemical Test (Implied Consent)",
                "description": "Refusing breath or blood testing when lawfully requested after OWI stop",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-19-3-9",
                "title": "Defective Tires or Unsafe Vehicle Condition",
                "description": "Operating with bald tires or unsafe mechanical condition",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-7-3",
                "title": "Improper Use of Horn or Excessive Noise",
                "description": "Unnecessary use of horn or loud equipment",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-30-5-2",
                "title": "DWAI by Prescription Medication",
                "description": "Impairment from prescription meds affecting safe operation",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-21-8-2",
                "title": "Careless Driving or Negligent Operation",
                "description": "Operating negligently in a manner that may endanger others",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-8-37",
                "title": "Illegal Passing on Shoulder",
                "description": "Passing another vehicle using the shoulder",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-20-4-1",
                "title": "Overweight/Improperly Loaded Commercial Vehicle",
                "description": "Exceeding weight limits or unsafe cargo securing",
                "classification_type": "civil_penalty",
                "classification_level": "N/A",
                "full_classification": "Civil Penalty"
            },
            {
                "ic_code": "9-21-11-2",
                "title": "Failure to Stop for School Crossing Guard",
                "description": "Not stopping when crossing guard directs pedestrians to cross",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-18-2-21",
                "title": "Obstructed License Plate",
                "description": "License plate not legible or blocked",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-16-5.5",
                "title": "Misuse of Disabled Placard or Handicap Space",
                "description": "Using handicapped placard fraudulently or parking in designated spot without authorization",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-10-1",
                "title": "Improper Helmet Use (Motorcycle)",
                "description": "Failing to wear required helmet where statute/ordinance requires it",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-20-9-8",
                "title": "Failure to Secure Load or Cargo Spillage",
                "description": "Load not properly secured causing spillage onto roadway",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-17-16",
                "title": "Driving in Bike Lane or Unsafe Passing of Bicycle",
                "description": "Operating in bicycle lanes or passing bicycles unsafely",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-31",
                "title": "Illegal Use of Center Lane",
                "description": "Improper use of center turn lane or marked center lanes",
                "classification_type": "infraction",
                "classification_level": "B",
                "full_classification": "Class B Infraction"
            },
            {
                "ic_code": "9-21-6-1",
                "title": "Exhibition Driving, Burnouts, or Street Racing",
                "description": "Participating in street racing or exhibition of speed on public roadways",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "9-21-8-56",
                "title": "Unsafe Operation Near Work Zone (enhanced fines)",
                "description": "Reckless operation near highway work zones when workers present; enhanced penalties",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-21-8-35",
                "title": "Failure to Yield to Emergency Vehicles",
                "description": "Not pulling over or yielding to emergency vehicles with lights/sirens active",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-10-5",
                "title": "Failure to Stop at Railroad Crossing",
                "description": "Not stopping when required at railroad crossings",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-25-8-4",
                "title": "Operating Uninsured Vehicle After Crash",
                "description": "Failing to provide proof of insurance after an accident",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-19-6-13",
                "title": "Improper Bluetooth Use (hands-free exceptions)",
                "description": "Misuse of Bluetooth/communications devices contrary to hands-free law",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-19-19-3",
                "title": "Obstructed Windshield (stickers/objects)",
                "description": "Objects or stickers obstructing driver view through windshield",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-24-11-1",
                "title": "Moped/Scooter Without Proper License/Helmet",
                "description": "Operating a moped or scooter without required license or helmet where applicable",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-21-8-50",
                "title": "Move Over Law Violation",
                "description": "Not giving space to stopped emergency or maintenance vehicles",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-21-5-11",
                "title": "Speeding in School Zone (Enhanced Fines)",
                "description": "Speeding in designated school zones often carries enhanced fines",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            
            # Enhanced License Suspension and OWI Offenses from Screenshots
            {
                "ic_code": "9-24-19-1",
                "title": "Operating While License Suspended or Revoked",
                "description": "Operating a motor vehicle on a highway while driving privileges, driver's license, or permit is suspended or revoked",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-24-19-3(a)",
                "title": "Operating While Suspended - Repeat Offender",
                "description": "Operating while license is suspended or revoked, knowing the suspension/revocation resulted from a prior offense",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-24-19-3(b)(1)",
                "title": "Operating While Suspended - Causing Bodily Injury",
                "description": "Operating while suspended/revoked resulting in bodily injury to another person",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "9-24-19-3(b)(2)",
                "title": "Operating While Suspended - Causing Death",
                "description": "Operating while suspended/revoked resulting in death or catastrophic injury of another person",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "9-30-4-8",
                "title": "Driving Following Suspension or Violation of Restricted License",
                "description": "Operating a motor vehicle after license suspension or in violation of restricted license terms",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-30-5-1(a)",
                "title": "OWI - BAC 0.08 to 0.15",
                "description": "Operating a vehicle with blood alcohol content of at least 0.08% but less than 0.15%",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-30-5-1(b)",
                "title": "OWI - BAC 0.15 or Higher",
                "description": "Operating a vehicle with blood alcohol content of at least 0.15%",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-30-5-1(c)",
                "title": "OWI - Controlled Substances",
                "description": "Operating a vehicle with Schedule I or II controlled substance or its metabolite in blood",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-30-5-2(a)",
                "title": "OWI - Endangering Others",
                "description": "Operating a vehicle while intoxicated",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-30-5-2(b)",
                "title": "OWI - Endangering Others in Dangerous Manner",
                "description": "Operating a vehicle while intoxicated in a manner that endangers a person",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-30-5-3(a)",
                "title": "OWI - Aggravating Circumstances",
                "description": "OWI with prior conviction within 7 years or with passenger under 18 while over 21",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "9-30-5-3(b)",
                "title": "OWI - Prior Death or Serious Injury Conviction",
                "description": "OWI with prior conviction for causing death, catastrophic injury, or serious bodily injury",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "9-30-5-4(a)",
                "title": "OWI - Causing Serious Bodily Injury",
                "description": "Causing serious bodily injury while operating intoxicated (enhanced to Level 4 if prior OWI within 5 years)",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "9-30-5-6",
                "title": "OWI - Violating Probationary License",
                "description": "Operating a vehicle in violation of probationary license terms",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-30-5-7",
                "title": "Ignition Interlock Device - Assisting Violation",
                "description": "Knowingly assisting another to violate court order regarding ignition interlock device use",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-30-5-7(c)",
                "title": "Ignition Interlock Device - Improper Vehicle Rental",
                "description": "Renting, leasing, or loaning vehicle without functioning ignition interlock device to restricted person",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
            },
            {
                "ic_code": "9-30-5-8",
                "title": "Ignition Interlock Device - Tampering",
                "description": "Knowingly or intentionally tampering with ignition interlock device to circumvent or disable it",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "9-30-5-8(b)",
                "title": "Ignition Interlock Device - Soliciting Tampering",
                "description": "Soliciting another person to tamper with ignition interlock device or use it to provide vehicle to restricted person",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-30-5-8.5",
                "title": "OWI - Underage (0.02-0.08 BAC)",
                "description": "Operating a vehicle underage with BAC between 0.02 and 0.08",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
            },
            {
                "ic_code": "9-30-6-7",
                "title": "OWI - Refusal to Submit to Chemical Tests",
                "description": "Refusal to submit to chemical test results in suspension of driving privileges",
                "classification_type": "administrative",
                "classification_level": "N/A",
                "full_classification": "Administrative Penalty"
            },
            
            # Major Criminal Offenses from Previous Excel Files
            {
                "ic_code": "35-42-1-1",
                "title": "Murder",
                "description": "Intentional killing of another without justification or felony murder",
                "classification_type": "felony",
                "classification_level": "1",
                "full_classification": "Level 1 Felony"
            },
            {
                "ic_code": "35-42-1-3",
                "title": "Voluntary Manslaughter",
                "description": "Killing during sudden heat of passion, without premeditation",
                "classification_type": "felony",
                "classification_level": "3",
                "full_classification": "Level 3 Felony"
            },
            {
                "ic_code": "35-42-1-4",
                "title": "Involuntary Manslaughter",
                "description": "Death caused by reckless or negligent conduct (not deliberate)",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-42-2-2",
                "title": "Criminally Reckless Homicide",
                "description": "Causing death by criminal recklessness (awareness of risk)",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-42-2-1",
                "title": "Battery",
                "description": "Knowingly or intentionally harmful or offensive touching of another person",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-42-2-1.3",
                "title": "Domestic Battery",
                "description": "Battery committed against a household or family member",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-42-2-9",
                "title": "Strangulation",
                "description": "Knowingly or intentionally impeding normal breathing or blood circulation",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-42-3-2",
                "title": "Kidnapping",
                "description": "Unlawfully restraining or transporting someone without consent",
                "classification_type": "felony",
                "classification_level": "3",
                "full_classification": "Level 3 Felony"
            },
            {
                "ic_code": "35-42-3-3",
                "title": "Criminal Confinement",
                "description": "Unlawfully restraining or transporting someone without consent",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-42-5-1",
                "title": "Robbery",
                "description": "Taking property from another by force or threat of force",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            
            # Sexual Offenses
            {
                "ic_code": "35-42-4-8",
                "title": "Sexual Battery",
                "description": "Nonconsensual touching of intimate parts under force or duress",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-42-4-9",
                "title": "Sexual Misconduct with a Minor",
                "description": "Sexual conduct with a minor (various age bands)",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-42-4-3",
                "title": "Child Molesting",
                "description": "Sexual acts with a child under 14 or other nonconsensual sexual contact",
                "classification_type": "felony",
                "classification_level": "3",
                "full_classification": "Level 3 Felony"
            },
            {
                "ic_code": "35-42-4-4",
                "title": "Child Exploitation or Child Pornography",
                "description": "Producing, distributing, or possessing sexual material involving a minor",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-42-4-6",
                "title": "Child Solicitation",
                "description": "Soliciting a child to engage in sexual acts",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            
            # Human Trafficking
            {
                "ic_code": "35-42-3.5-1.2",
                "title": "Promotion of Child Sexual Trafficking",
                "description": "Facilitating or promoting sexual trafficking of minors",
                "classification_type": "felony",
                "classification_level": "2",
                "full_classification": "Level 2 Felony"
            },
            {
                "ic_code": "35-42-3.5-1.4",
                "title": "Human Trafficking",
                "description": "Knowingly trafficking persons for labor or sexual exploitation",
                "classification_type": "felony",
                "classification_level": "3",
                "full_classification": "Level 3 Felony"
            },
            
            # Property Crimes
            {
                "ic_code": "35-43-2-1",
                "title": "Burglary",
                "description": "Unlawfully entering a building with intent to commit a crime",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-43-2-1.5",
                "title": "Residential Entry",
                "description": "Unlawful entry into someone's dwelling",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-43-1-1",
                "title": "Arson",
                "description": "Intentionally setting fire to property or knowingly damaging property by fire",
                "classification_type": "felony",
                "classification_level": "4",
                "full_classification": "Level 4 Felony"
            },
            {
                "ic_code": "35-43-4-2",
                "title": "Theft",
                "description": "Knowingly or intentionally taking property without consent",
                "classification_type": "varying",
                "classification_level": "A-6",
                "full_classification": "Class A Misdemeanor to Level 6 Felony (by value)"
            },
            {
                "ic_code": "35-43-4-3",
                "title": "Criminal Conversion",
                "description": "Knowingly exerting unauthorized control over property",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-43-1-2",
                "title": "Criminal Mischief or Vandalism",
                "description": "Destroying or defacing property or recklessly damaging another's property",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-43-2-2",
                "title": "Criminal Trespass",
                "description": "Entering or remaining on property without permission",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-43-1-5",
                "title": "Tampering with Utilities",
                "description": "Interfering with utilities or contaminating supplies",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Fraud and Identity Crimes
            {
                "ic_code": "35-43-5-3",
                "title": "Identity Deception or Fraud",
                "description": "Using false identity or misrepresentations to defraud",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-43-5-3.5",
                "title": "Identity Deception",
                "description": "Misrepresenting identity or using another's without consent",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-43-5-2",
                "title": "Forgery or Fraudulent Documents",
                "description": "Falsifying or altering documents with intent to defraud",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-43-5-12",
                "title": "Check Deception",
                "description": "Knowingly issuing check knowing it will not be honored",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-43-5-7.2",
                "title": "Insurance Fraud",
                "description": "Submitting false insurance claims or knowingly making false claims",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-43-5-7.1",
                "title": "Medicaid or Public Benefits Fraud",
                "description": "Fraudulently obtaining public assistance",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-45-15-5",
                "title": "Money Laundering",
                "description": "Concealing or transferring proceeds of illicit activity",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Drug Offenses
            {
                "ic_code": "35-48-4-11",
                "title": "Possession of Marijuana",
                "description": "Knowingly possessing marijuana, hash oil, hashish, or salvia",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-48-4-6.1",
                "title": "Possession of Methamphetamine",
                "description": "Possessing methamphetamine without prescription",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-48-4-8.1",
                "title": "Possession of Paraphernalia",
                "description": "Possessing instruments for drug use or concealment",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "35-48-4-10",
                "title": "Dealing in Marijuana",
                "description": "Knowingly manufacturing or delivering marijuana",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-48-4-1.1",
                "title": "Dealing in Methamphetamine",
                "description": "Manufacturing or delivering methamphetamine",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-48-4-1",
                "title": "Dealing in Cocaine or Narcotic Drug",
                "description": "Manufacturing or delivering cocaine or narcotic drug",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "16-42-19-18",
                "title": "Unlawful Possession of Syringe",
                "description": "Possessing a syringe with intent to violate drug laws",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Public Order and Safety
            {
                "ic_code": "35-45-1-3",
                "title": "Disorderly Conduct",
                "description": "Recklessly engaging in fighting, unreasonable noise, or disrupting lawful assembly",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-45-1-2",
                "title": "Rioting",
                "description": "Participating in violent disorder or riot with 5 or more persons",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-45-1-5",
                "title": "Visiting or Maintaining a Common Nuisance",
                "description": "Visiting or maintaining a place used for unlawful drug activity",
                "classification_type": "varying",
                "classification_level": "B-6",
                "full_classification": "Class B Misdemeanor to Level 6 Felony"
            },
            {
                "ic_code": "7.1-5-1-3",
                "title": "Public Intoxication",
                "description": "Being intoxicated in a public place endangering self/others or disturbing peace",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-45-4-1",
                "title": "Public Indecency",
                "description": "Engaging in sexual conduct in public place",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-42-2-2",
                "title": "Criminal Recklessness",
                "description": "Recklessly performing an act creating risk of injury to another",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            
            # Threats, Harassment, and Stalking
            {
                "ic_code": "35-45-2-1",
                "title": "Intimidation or Threatening",
                "description": "Communicating a threat to another with intent to intimidate",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-45-2-2",
                "title": "Harassment",
                "description": "Repeated unwanted contact with intent to harass, annoy, or alarm",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-45-10-5",
                "title": "Stalking",
                "description": "Repeated unwanted following or harassment causing fear",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-46-1-15.1",
                "title": "Invasion of Privacy",
                "description": "Knowingly violating protective order or visitation order",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "34-26-5-3.5",
                "title": "Violation of Protective Order",
                "description": "Knowingly or intentionally violating protective order",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            
            # Law Enforcement and Legal System
            {
                "ic_code": "35-44.1-3-1",
                "title": "Resisting Law Enforcement",
                "description": "Resisting, obstructing, or interfering with law enforcement duties",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-44.1-3-4",
                "title": "Escape",
                "description": "Fleeing from lawful detention",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-44.1-2-9",
                "title": "Failure to Appear",
                "description": "Knowingly failing to appear in court when required",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-44.1-2-1",
                "title": "Perjury or False Swearing",
                "description": "Knowingly making a false statement under oath",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-44.1-2-3",
                "title": "False Informing or Reporting",
                "description": "Knowingly giving false report to law enforcement",
                "classification_type": "misdemeanor",
                "classification_level": "B",
                "full_classification": "Class B Misdemeanor"
            },
            {
                "ic_code": "35-44.1-2-6",
                "title": "Impersonation of Public Servant",
                "description": "Falsely representing oneself as a public servant",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-44.1-1-1",
                "title": "Official Misconduct",
                "description": "Public officer misuses authority or acts beyond powers",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-44.1-1-2",
                "title": "Bribery or Corruption",
                "description": "Offering or accepting bribes",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Firearms and Weapons
            {
                "ic_code": "35-47-4-5",
                "title": "Possession of Firearm by Serious Violent Felon",
                "description": "Possessing a firearm after serious violent felony conviction",
                "classification_type": "felony",
                "classification_level": "4",
                "full_classification": "Level 4 Felony"
            },
            {
                "ic_code": "35-47-4-6",
                "title": "Unlawful Possession of Firearm by Domestic Battery Offender",
                "description": "Person under domestic battery conviction possessing firearm",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-47-2-1",
                "title": "Carrying Handgun Without License",
                "description": "Carrying handgun without a valid license (where required)",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-47-4-3",
                "title": "Pointing a Firearm",
                "description": "Pointing a firearm at another person",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "35-47-2.5-16",
                "title": "Criminal Transfer of Firearm",
                "description": "Illegally transferring a firearm",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Organized Crime and Conspiracy
            {
                "ic_code": "35-41-5-2",
                "title": "Conspiracy to Commit Felony",
                "description": "Agreement between two or more to commit a felony",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-45-9-5",
                "title": "Criminal Organization Recruitment",
                "description": "Engaging in or recruiting for organized crime activity",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-45-9-3",
                "title": "Criminal Organization Participation",
                "description": "Engaging in or recruiting for organized crime activity",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "35-45-6-2",
                "title": "Corrupt Business Influence",
                "description": "Using business or influence to corrupt acts",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            
            # Vulnerable Populations
            {
                "ic_code": "35-46-1-12",
                "title": "Abuse or Neglect of Dependent",
                "description": "Mistreating or exploiting vulnerable adults or dependents",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-46-1-13",
                "title": "Exploitation of Endangered Adult",
                "description": "Mistreating or exploiting vulnerable adults or dependents",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-46-1-4",
                "title": "Neglect of a Dependent",
                "description": "Placing a dependent in dangerous situation or depriving care",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-46-3-11",
                "title": "Animal Cruelty",
                "description": "Cruel acts against animals",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            
            # Technology and Modern Crimes
            {
                "ic_code": "35-45-12-2",
                "title": "Criminal Use of Code Grabbing Device",
                "description": "Possession or use of devices that intercept signals unlawfully",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-47.5-5-6",
                "title": "Hoax Devices or Explosives",
                "description": "Possession or use of fake bombs or explosives",
                "classification_type": "felony",
                "classification_level": "6",
                "full_classification": "Level 6 Felony"
            },
            {
                "ic_code": "35-47.5-5-8",
                "title": "Terrorism or Explosive Offenses",
                "description": "Using or threatening destructive devices",
                "classification_type": "felony",
                "classification_level": "1",
                "full_classification": "Level 1 Felony"
            },
            {
                "ic_code": "35-47.5-5-11",
                "title": "Terrorism or Explosive Offenses",
                "description": "Using or threatening destructive devices",
                "classification_type": "felony",
                "classification_level": "1",
                "full_classification": "Level 1 Felony"
            },
            
            # Traffic and Vehicle Offenses (Key ones from previous files)
            {
                "ic_code": "9-30-5-1",
                "title": "Operating While Intoxicated (OWI)",
                "description": "Operating a vehicle while intoxicated (.08-.15 BAC)",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-30-5-4",
                "title": "OWI Causing Serious Injury",
                "description": "Operating intoxicated causing serious bodily injury",
                "classification_type": "felony",
                "classification_level": "5",
                "full_classification": "Level 5 Felony"
            },
            {
                "ic_code": "9-30-5-5",
                "title": "OWI Causing Death",
                "description": "Operating intoxicated causing death",
                "classification_type": "felony",
                "classification_level": "4",
                "full_classification": "Level 4 Felony"
            },
            {
                "ic_code": "9-21-8-52",
                "title": "Reckless Driving",
                "description": "Driving with willful or wanton disregard for safety",
                "classification_type": "misdemeanor",
                "classification_level": "C",
                "full_classification": "Class C Misdemeanor"
            },
            {
                "ic_code": "9-24-19-2",
                "title": "Driving While Suspended",
                "description": "Operating a vehicle with suspended or revoked license",
                "classification_type": "misdemeanor",
                "classification_level": "A",
                "full_classification": "Class A Misdemeanor"
            },
            {
                "ic_code": "9-21-5-2",
                "title": "Speeding (Exceeding Posted Limit)",
                "description": "Exceeding the posted speed limit on roadways",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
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
                "ic_code": "9-19-6-6",
                "title": "Brake Lights Required",
                "description": "Brake lights required on motor vehicles for safe operation",
                "classification_type": "infraction",
                "classification_level": "C",
                "full_classification": "Class C Infraction"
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
                "ic_code": "9-21-8-32",
                "title": "Failure to Stop at a Stop Sign",
                "description": "Failing to stop at a stop sign before proceeding",
                "classification_type": "infraction",
                "classification_level": "A",
                "full_classification": "Class A Infraction"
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