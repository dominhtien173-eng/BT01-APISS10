from fastapi import FastAPI, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float

app = FastAPI()

@app.post("/products")
def create_product(product: ProductCreate):
    db = SessionLocal() # Mở kết nối MySQL
    
    new_product = ProductModel(
        sku=product.sku,
        name=product.name,
        price=product.price
    )
    db.add(new_product) # Thêm vào session
    
    return {
        "message": "Product prepared successfully", 
        "data": {"sku": product.sku, "name": product.name}
    }
# STT 1
# Hành vi lỗi:
# - Thiếu lệnh db.commit() sau db.add(new_product).
#
# Hậu quả:
# - Dữ liệu chỉ được thêm vào Session, không được lưu vĩnh viễn vào bảng products trong MySQL.
# - API vẫn trả về thành công nhưng database không có bản ghi mới.
#
# Cách khắc phục:
# - Gọi db.commit() sau db.add(new_product) để xác nhận transaction và ghi dữ liệu xuống database.

# STT 2
# Hành vi lỗi:
# - Không đóng Session sau khi xử lý (thiếu db.close()).
#
# Hậu quả:
# - Kết nối MySQL không được giải phóng, dễ gây rò rỉ kết nối (connection leak).
# - Nhiều request liên tiếp có thể làm cạn connection pool và ảnh hưởng hiệu năng.
#
# Cách khắc phục:
# - Gọi db.close() sau khi xử lý (nên đặt trong khối finally) để luôn giải phóng kết nối.