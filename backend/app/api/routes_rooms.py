from fastapi import APIRouter, Depends, HTTPException
from app.domain.models import DomainError
from app.rooms.manager import RoomManager
from app.rooms.schemas import CreateRoomRequest, JoinRoomRequest, RoomCredentialsResponse

router = APIRouter(prefix="/rooms", tags=["rooms"])


def get_room_manager() -> RoomManager:
    raise NotImplementedError("Se inyecta desde main.py")


@router.post("", response_model=RoomCredentialsResponse, status_code=201)
def create_room(
    body: CreateRoomRequest,
    manager: RoomManager = Depends(get_room_manager),
) -> RoomCredentialsResponse:
    code, player_id, token = manager.create_room(body.host_name, body.word_length)
    return RoomCredentialsResponse(room_code=code, player_id=player_id, player_token=token)


@router.post("/{room_code}/join", response_model=RoomCredentialsResponse)
def join_room(
    room_code: str,
    body: JoinRoomRequest,
    manager: RoomManager = Depends(get_room_manager),
) -> RoomCredentialsResponse:
    try:
        code, player_id, token = manager.join_room(room_code, body.player_name)
        return RoomCredentialsResponse(room_code=code, player_id=player_id, player_token=token)
    except DomainError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc