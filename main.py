from fastapi import FastAPI, HTTPException
from starlette import status
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

app = FastAPI()

class MarketLocation(str, Enum):
    TERMINUS = "Terminus"
    KATAKO = "Katako"
    BUKURU = "Bukuru"
    FARIN_GADA = "Farin Gada"
    BUILDING_MATERIALS = "Building Materials"

class Category(str, Enum):
    VEGETABLES = "Vegetables"
    FRUITS = "Fruits"
    GRAINS = "Grains"
    LEGUMES = "Legumes"
    TUBERS = "Tubers"

class DeliveryArea(str, Enum):
    RAYFIELD = "Rayfield"
    BUKURU = "Bukuru"
    TERMINUS = "Terminus"
    JOS_SOUTH = "Jos South"

class VendorCreate(BaseModel):
    name: str
    market_location: MarketLocation
    phone: str

class ProduceCreate(BaseModel):
    vendor_id: int
    name: str   
    quantity_kg: float
    price_per_kg: float
    category: Category
    is_available: bool

class OrderCreate(BaseModel):
    produce_id: int
    buyer_name: str
    buyer_phone: str
    quantity_kg: float
    delivery_area: DeliveryArea

class VendorInDb(VendorCreate):
    id: int
    created_at: datetime

class ProduceInDb(ProduceCreate):
    id: int
    created_at: datetime

class OrderInDb(OrderCreate):
    id: int
    total_price: float
    status: str = "Pending"
    order_date: datetime


class Database:
    def __init__(self):
        self._vendors: Dict[int, VendorInDb] = {}
        self._produces: Dict[int, ProduceInDb] = {}
        self._orders: Dict[int, OrderInDb] = {}
        self.vendor_id = 1
        self.produce_id = 1
        self.order_id = 1

    def add_vendor(self, vendor: VendorInDb):
        for vendor_details in self._vendors.values():
            if vendor_details.name == vendor.name:
                return None
            
        self._vendors[vendor.id] = vendor
        self.vendor_id += 1
        return vendor

    def add_produce(self, produce: ProduceInDb):
        produce.id = self.produce_id
        self._produces[self.produce_id] = produce
        self.produce_id += 1
        return produce

    def add_order(self, order: OrderInDb):
        order.id = self.order_id
        self._orders[self.order_id] = order
        self.order_id += 1
        return order

db_instance = Database()

@app.get("/")
def read_root():
    return {
        "message": "Welcome to Jos Market Produce API"
        }

@app.post("/vendors", status_code=status.HTTP_201_CREATED)
def create_vendor(vendor_data: VendorCreate):
    
    if not (len(vendor_data.phone) == 11):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number must be exactly 11 digits long."
        )

    new_vendor = VendorInDb(
        **vendor_data.model_dump(),
        id=db_instance.vendor_id,
        created_at=datetime.utcnow()
    )
    
    vendor_result = db_instance.add_vendor(new_vendor)
    
    if not vendor_result:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Vendor with name '{vendor_data.name}' already exists."
        )
        
    return {
        "success": True,
        "data": vendor_result,
        "message": "Vendor registered successfully."
    }

@app.get("/vendors", status_code=status.HTTP_200_OK)
def get_vendors():
    return {
        "success": True,
        "data": list(db_instance._vendors.values()),
        "message": "Vendors retrieved successfully."
    }
@app.get("/vendors/{vendor_id}", status_code=status.HTTP_200_OK)
def get_vendor(vendor_id: int):
    vendor = db_instance._vendors.get(vendor_id)
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vendor with ID {vendor_id} not found."
        )
    return {
        "success": True,
        "data": vendor,
        "message": "Vendor retrieved successfully."
    }

@app.delete("/vendors/{vendor_id}", status_code=status.HTTP_200_OK)
def delete_vendor(vendor_id: int):
    vendor = db_instance._vendors.pop(vendor_id, None)
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vendor with ID {vendor_id} not found."
        )
    return {
        "success": True,
        "data": vendor,
        "message": "Vendor deleted successfully."
    }


@app.post("/produces", status_code=status.HTTP_201_CREATED)
def create_produce(produce_data: ProduceCreate):
    new_produce = ProduceInDb(
        **produce_data.model_dump(),
        id=db_instance.produce_id,
        created_at=datetime.utcnow()
    )
    produce_result = db_instance.add_produce(new_produce)
    return {
        "success": True,
        "data": produce_result,
        "message": "Produce added successfully."
    }
@app.get("/produces", status_code=status.HTTP_200_OK)
def get_produces():
    return {
        "success": True,
        "data": list(db_instance._produces.values()),
        "message": "Produces retrieved successfully."
    }

@app.get("/produces/{produce_id}", status_code=status.HTTP_200_OK)
def get_produce(produce_id: int):
    produce = db_instance._produces.get(produce_id)
    if not produce:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produce with ID {produce_id} not found."
        )
    return {
        "success": True,
        "data": produce,
        "message": "Produce retrieved successfully."
    }
