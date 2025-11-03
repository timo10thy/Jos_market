from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
from typing import List

app = FastAPI()

vendor_id = 1

def generate_vendor_id():
    global vendor_id
    current_id = vendor_id
    vendor_id += 1
    return current_id

produce_id = 1

def generate_produce_id():
    global produce_id
    current_id = produce_id
    produce_id += 1
    return current_id

orders_id = 1

def generate_order_id():
    global orders_id
    current_id = orders_id
    orders_id += 1
    return current_id


class VendorRequest(BaseModel):
    name: str
    market_location: str
    phone: str


class Vendor(VendorRequest):
    id: int
    created_at: datetime


class VendorDatabase:
    def __init__(self):
        self.sellers: List[Vendor] = []

    def add_vendor(self, vendor: Vendor):
        self.sellers.append(vendor)

    def get_all_vendors(self):
        return self.sellers

    def get_vendor_by_id(self, vendor_id: int):
        for vendor in self.sellers:
            if vendor.id == vendor_id:
                return vendor
        return None


vendors_records = VendorDatabase()


@app.get("/")
def home():
    return {"message": "Welcome to Jos Market were Vendors the meet Buyers at affordable price"}


@app.post("/vendors")
def add_vendor(seller: VendorRequest):
    for existing_vendor in vendors_records.sellers:
        if existing_vendor.name.lower() == seller.name.lower():
            return {
                "success": False,
                "message": "Vendor name already exists"
            }

    new_vendor = Vendor(
        id=generate_vendor_id(),
        name=seller.name,
        market_location=seller.market_location,
        phone=seller.phone,
        created_at=datetime.utcnow()
    )

    vendors_records.add_vendor(new_vendor)

    return {
        "success": True,
        "data": new_vendor,
        "message": "Vendor added successfully"
    }


@app.get("/vendors")
def get_all_vendors():
    return {
        "success": True,
        "data": vendors_records.get_all_vendors()
    }


@app.get("/vendors/{id}")
def get_vendor_by_id(id: int):
    vendor = vendors_records.get_vendor_by_id(id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    vendor_data = vendor.dict()
    vendor_data["produce"] = []

    return {
        "success": True,
        "data": vendor_data
    }


@app.put("/vendors/{id}")
def update_vendor(id: int, updated_data: VendorRequest):
    vendor = vendors_records.get_vendor_by_id(id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    vendor.name = updated_data.name
    vendor.market_location = updated_data.market_location
    vendor.phone = updated_data.phone

    return {
        "success": True,
        "message": "Vendor updated successfully",
        "data": vendor
    }


@app.delete("/vendors/{id}")
def delete_vendor(id: int):
    vendor = vendors_records.get_vendor_by_id(id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    vendors_records.sellers.remove(vendor)

    return {
        "success": True,
        "message": "Vendor deleted successfully"
    }


class ProduceRequest(BaseModel):
    name: str
    price: float
    quantity: int
    vendor_id: int


class Produce(ProduceRequest):
    id: int
    vendor_id: int
    created_at: datetime

class ProduceDatabase:
    def __init__(self):
        self.products: List[Produce] = []

    def add_produce(self, produce: Produce):
        self.products.append(produce)

    def get_all_produce(self):
        return self.products

    def get_produce_by_vendor(self, vendor_id: int):
        return [p for p in self.products if p.vendor_id == vendor_id]

produce_records = ProduceDatabase()

class ProduceUpdate(BaseModel):
    name: str
    price: float
    quantity: int


class ProduceStockUpdate(BaseModel):
    quantity: int

@app.post("/produce")
def add_produce(item: ProduceRequest):
    vendor = vendors_records.get_vendor_by_id(item.vendor_id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    new_produce = Produce(
        id=generate_produce_id(),
        name=item.name,
        price=item.price,
        quantity=item.quantity,
        vendor_id=item.vendor_id,
        created_at=datetime.utcnow()
    )

    produce_records.add_produce(new_produce)

    return {
        "success": True,
        "message": "Produce added successfully",
        "data": new_produce.dict()
    }

@app.get("/produce/{id}")
def get_produce_by_id(id: int):
    for item in produce_records.products:
        if item.id == id:
            vendor = vendors_records.get_vendor_by_id(item.vendor_id)
            produce_data = item.dict()
            produce_data["vendor"] = vendor.dict() if vendor else None

            return {
                "success": True,
                "data": produce_data,
                "message": "Produce details retrieved successfully"
            }
    raise HTTPException(status_code=404, detail="Produce not found")


@app.put("/produce/{id}")
def update_produce(id: int, updated_data: ProduceUpdate):
    for item in produce_records.products:
        if item.id == id:
            item.name = updated_data.name
            item.price = updated_data.price
            item.quantity = updated_data.quantity

            return {
                "success": True,
                "message": "Produce updated successfully",
                "data": item.dict()
            }

    raise HTTPException(status_code=404, detail="Produce not found")


@app.patch("/produce/{id}/stock")
def update_produce_stock(id: int, stock_data: ProduceStockUpdate):
    for item in produce_records.products:
        if item.id == id:
            item.quantity = stock_data.quantity

            return {
                "success": True,
                "message": "Produce stock updated successfully",
                "data": item.dict()
            }

    raise HTTPException(status_code=404, detail="Produce not found")


@app.delete("/produce/{id}")
def delete_produce(id: int):
    for item in produce_records.products:
        if item.id == id:
            produce_records.products.remove(item)
            return {
                "success": True,
                "message": "Produce deleted successfully"
            }
    
    raise HTTPException(status_code=404, detail="Produce not found")

@app.get("/produce")
def get_all_produce(vendor_id: int or None = None):
    items = produce_records.products
    result = []
    for item in items:
        if vendor_id is None or item.vendor_id == vendor_id:
            result.append(item.dict())  
    return {
        "success": True,
        "data": result
    }

class OrderRequest(BaseModel):
    produce_id: int

    buyer_phone: str

    quantity_kg: float

    delivery_area: str

class Orders(OrderRequest):
    id: int

    produce_name: str

    total_price: float

    status: str

    order_date: datetime 

class OrderDatabase:
    def __init__(self):
        self.purchase: List[Orders] = []

    def receive_order(self, bought: Orders):
        self.purchase.append(bought)

    def return_all_orders(self):
        return self.purchase

order_record = OrderDatabase()

class OrderStatusUpdate(BaseModel):
    status: str

@app.post("/orders/{id}")
def place_orders(id: int, purchase: OrderRequest):
    
    for existing_produce in produce_records.products:
        if existing_produce.id == id:

            if existing_produce.quantity < purchase.quantity_kg:
                return {
                    "success": False,
                    "message": "Requested quantity is greater than available stock"
                }
           
            total_price = existing_produce.price * purchase.quantity_kg
            existing_produce.quantity -= purchase.quantity_kg

            new_order = Orders(
                id=generate_order_id(),
                produce_id=id,
                buyer_phone=purchase.buyer_phone,
                produce_name=existing_produce.name,
                quantity_kg=purchase.quantity_kg,
                total_price=total_price,
                delivery_area=purchase.delivery_area,
                status="pending",
                order_date=datetime.utcnow()
            )

           
            order_record.receive_order(new_order)

            return {
                "success": True,
                "message": "Order placed successfully",
                "data": new_order
            }
    raise HTTPException(status_code=404, detail="Produce not found")

            
@app.get("/orders")
def get_all_orders(orders_id: int or None = None):
    order_items = order_record.purchase
    placing_orders = []

    for order in order_items:
        
        if orders_id is None or order.id == orders_id:
            placing_orders.append(order.dict())

    return {
        "success": True,
        "data": placing_orders
    }


@app.get("/orders/{id}")
def get_order_by_id(id : int):
    for order in order_record.purchase:
        if order.id == id:
            return{
                "success": True,
                "data": order,
                "message" : "Order comfirm"

            }
    raise HTTPException(status_code=404, detail="Order not found")

@app.patch("/orders/{id}/status")
def partial_update(id : int, status_update : OrderStatusUpdate):
    for order in order_record.purchase:
        if order.id == id:
            order.status = status_update.status
            return {
                "success": True,
                "message": "Status deliver",
                "data": order

            }
    raise HTTPException(status_code=404, detail="Order not found")

