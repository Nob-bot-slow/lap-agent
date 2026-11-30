from pydantic import BaseModel, ConfigDict
#返回给前端的数据

class LabResponse(BaseModel):
    id: int
    name : str
    location: str | None = None
    capacity : int
    open_time : str | None = None
    close_time :str | None = None
    description: str | None = None
    img : str | None = None
    status: int

    model_config = ConfigDict(from_attributes=True)#转换为josn格式

class LabCreateRequest(BaseModel):
    name: str
    location: str | None = None
    capacity: int = 0
    open_time: str | None = None
    close_time: str | None = None
    description: str | None = None
    img: str | None = None
    status: int = 1


class LabUpdateRequest(BaseModel):
    name: str
    location: str | None = None
    capacity: int = 0
    open_time: str | None = None
    close_time: str | None = None
    description: str | None = None
    img: str | None = None
    status: int = 1






