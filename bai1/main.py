from fastapi import FastAPI, status, HTTPException, Request
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

app = FastAPI(version="1.0.0", title="API hệ thống Đặt vé xem phim online")

tickets_db = [
    {
        "id": 1,
        "movie_name": "Doctor Strange 3",
        "room_code": "IMAX-01",
        "quantity": 2,
        "status": "confirmed",
        "created_at": "2026-07-01T19:00:00Z",
    },
    {
        "id": 2,
        "movie_name": "Avatar 3",
        "room_code": "PREMIUM-02",
        "quantity": 1,
        "status": "confirmed",
        "created_at": "2026-07-01T20:15:00Z",
    },
]


class TicketCreate(BaseModel):
    movie_name: str = Field(..., min_length=1)
    room_code: str = Field(..., min_length=1)
    quantity: int = Field(..., ge=1, le=10)


def create_envelope(
    status_code: int, message: str, data=None, error=None, path: str = ""
):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "path": path,
    }


@app.get("/tickets", status_code=status.HTTP_200_OK)
def get_tiket(request: Request):
    """Lấy danh sách vé"""
    return create_envelope(
        200,
        "Lấy danh sách vé thành công!",
        data=tickets_db,
        error="null",
        path=request.url.path,
    )


@app.post("/tickets", status_code=status.HTTP_201_CREATED)
def create_tiket(ticket: TicketCreate, request: Request):
    """Thêm vé"""
    all_id = [id["id"] for id in tickets_db]
    id_auto = max(all_id) + 1
    for t in tickets_db:
        if t["movie_name"] == ticket.movie_name and t["room_code"] == ticket.room_code:
            return create_envelope(
                400,
                "Lỗi: Vé xem phim tại phòng chiếu này đã được đặt!",
                data="null",
                error="ERR-CINE-01: Ticket conflict for movie and room combination.",
                path=request.url.path,
            )
    new_ticket = {
        "id": id_auto,
        "movie_name": ticket.movie_name,
        "room_code": ticket.room_code,
        "quantity": ticket.quantity,
        "status": "confirmed",
        "created_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    tickets_db.append(new_ticket)
    return create_envelope(
        201, "Đặt vé thành công!", data=new_ticket, error="null", path=request.url.path
    )


# 3. API hủy vé
@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int, request: Request):
    """Xóa theo id"""
    ticket_to_remove = next((t for t in tickets_db if t["id"] == ticket_id), None)

    if not ticket_to_remove:
        raise HTTPException(
            status_code=404,
            detail=create_envelope(
                404,
                "Lỗi: Không tìm thấy mã vé yêu cầu!",
                error="ERR-CINE-02: Ticket ID does not exist.",
                path=request.url.path,
            ),
        )

    tickets_db.remove(ticket_to_remove)
    return create_envelope(200, "Hủy vé thành công!", path=request.url.path)
