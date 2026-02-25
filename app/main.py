from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

app = FastAPI(title="Autonomy Certification API - R10")

# In-memory storage
certifications_db: dict = {}


class Certification(BaseModel):
    id: str
    name: str
    level: str
    status: str
    created_at: str
    expires_at: Optional[str] = None


class CertificationCreate(BaseModel):
    name: str
    level: str
    expires_at: Optional[str] = None


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "autonomy-cert-api-r10"}


@app.get("/certifications", response_model=List[Certification])
def list_certifications():
    return list(certifications_db.values())


@app.post("/certifications", response_model=Certification)
def create_certification(cert: CertificationCreate):
    cert_id = str(uuid.uuid4())[:8]
    now = datetime.utcnow().isoformat()
    
    certification = Certification(
        id=cert_id,
        name=cert.name,
        level=cert.level,
        status="active",
        created_at=now,
        expires_at=cert.expires_at
    )
    
    certifications_db[cert_id] = certification
    return certification


@app.get("/certifications/{cert_id}", response_model=Certification)
def get_certification(cert_id: str):
    if cert_id not in certifications_db:
        raise HTTPException(status_code=404, detail="Certification not found")
    return certifications_db[cert_id]


@app.delete("/certifications/{cert_id}")
def delete_certification(cert_id: str):
    if cert_id not in certifications_db:
        raise HTTPException(status_code=404, detail="Certification not found")
    del certifications_db[cert_id]
    return {"deleted": True, "id": cert_id}
