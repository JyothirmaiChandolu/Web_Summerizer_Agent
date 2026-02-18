from pydantic import BaseModel
from typing import List, Optional

class ResearchRequest(BaseModel):
    query: str
    num_sources: Optional[int] = 4
    language: Optional[str] = "en"

class DownloadRequest(BaseModel):
    query: str
    summary: str

class SourceResult(BaseModel):
    title: str
    link: str
    snippet: str
    status: str
    summary: Optional[str] = None

class ResearchResponse(BaseModel):
    stage: str
    message: str
    sources: Optional[List[SourceResult]] = None
    final_summary: Optional[str] = None