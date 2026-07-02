from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database.session import get_db
from backend.models.domain import User, Message, Chat, ChatMember, Department, Team, Project
from backend.schemas.domain import MessageCreate, MessageResponse, ChatCreate, ChatResponse, ChatMemberAdd
from backend.routers.auth import get_current_user
from backend.security.auth import encrypt_message, decrypt_message
from typing import List, Optional

router = APIRouter(prefix="/chat", tags=["chat"])

def find_or_create_direct_chat(db: Session, user1_id: int, user2_id: int) -> Chat:
    # Check if a direct chat room already exists between these two users
    from sqlalchemy import text
    stmt = """
        SELECT c.id FROM chats c
        JOIN chat_members m1 ON c.id = m1.chat_id
        JOIN chat_members m2 ON c.id = m2.chat_id
        WHERE c.chat_type = 'Direct' AND m1.user_id = :u1 AND m2.user_id = :u2
    """
    res = db.execute(text(stmt), {"u1": user1_id, "u2": user2_id}).first()
    if res:
        chat = db.query(Chat).filter(Chat.id == res[0]).first()
        return chat

    # Create new direct chat room
    new_chat = Chat(chat_type="Direct")
    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)

    db.add(ChatMember(chat_id=new_chat.id, user_id=user1_id))
    db.add(ChatMember(chat_id=new_chat.id, user_id=user2_id))
    db.commit()
    return new_chat

@router.get("/rooms", response_model=List[ChatResponse])
def get_chat_rooms(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Get all rooms the user is a member of
    rooms = db.query(Chat).join(ChatMember, Chat.id == ChatMember.chat_id).filter(ChatMember.user_id == current_user.id).all()
    
    # Also automatically add/ensure department, team, and project chats the user should be in!
    from sqlalchemy import text
    # Department chat
    if current_user.department_id:
        dept = db.query(Department).filter(Department.id == current_user.department_id).first()
        if dept:
            dept_chat = db.query(Chat).filter(Chat.chat_type == "Department", Chat.chat_name == f"Department: {dept.department_name}").first()
            if not dept_chat:
                dept_chat = Chat(chat_name=f"Department: {dept.department_name}", chat_type="Department", created_by=current_user.id)
                db.add(dept_chat)
                db.commit()
                db.refresh(dept_chat)
            # Ensure user is a member
            member = db.query(ChatMember).filter(ChatMember.chat_id == dept_chat.id, ChatMember.user_id == current_user.id).first()
            if not member:
                db.add(ChatMember(chat_id=dept_chat.id, user_id=current_user.id))
                db.commit()
            if dept_chat not in rooms:
                rooms.append(dept_chat)

    # Teams chats
    stmt_teams = "SELECT team_id FROM team_members WHERE user_id = :uid"
    team_ids = [r[0] for r in db.execute(text(stmt_teams), {"uid": current_user.id}).fetchall()]
    for tid in team_ids:
        team = db.query(Team).filter(Team.id == tid).first()
        if team:
            team_chat = db.query(Chat).filter(Chat.chat_type == "Team", Chat.chat_name == f"Team: {team.team_name}").first()
            if not team_chat:
                team_chat = Chat(chat_name=f"Team: {team.team_name}", chat_type="Team", created_by=current_user.id)
                db.add(team_chat)
                db.commit()
                db.refresh(team_chat)
            # Ensure user is member
            member = db.query(ChatMember).filter(ChatMember.chat_id == team_chat.id, ChatMember.user_id == current_user.id).first()
            if not member:
                db.add(ChatMember(chat_id=team_chat.id, user_id=current_user.id))
                db.commit()
            if team_chat not in rooms:
                rooms.append(team_chat)

    # Project chats
    stmt_projs = "SELECT project_id FROM project_members WHERE user_id = :uid"
    proj_ids = [r[0] for r in db.execute(text(stmt_projs), {"uid": current_user.id}).fetchall()]
    # also if manager
    pm_projs = db.query(Project).filter(Project.project_manager == current_user.id).all()
    for p in pm_projs:
        if p.id not in proj_ids:
            proj_ids.append(p.id)

    for pid in proj_ids:
        proj = db.query(Project).filter(Project.id == pid).first()
        if proj:
            proj_chat = db.query(Chat).filter(Chat.chat_type == "Project", Chat.chat_name == f"Project: {proj.project_name}").first()
            if not proj_chat:
                proj_chat = Chat(chat_name=f"Project: {proj.project_name}", chat_type="Project", created_by=current_user.id)
                db.add(proj_chat)
                db.commit()
                db.refresh(proj_chat)
            # Ensure user is member
            member = db.query(ChatMember).filter(ChatMember.chat_id == proj_chat.id, ChatMember.user_id == current_user.id).first()
            if not member:
                db.add(ChatMember(chat_id=proj_chat.id, user_id=current_user.id))
                db.commit()
            if proj_chat not in rooms:
                rooms.append(proj_chat)

    return rooms

@router.post("/rooms", response_model=ChatResponse)
def create_chat_room(room: ChatCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    new_chat = Chat(chat_name=room.chat_name, chat_type=room.chat_type, created_by=current_user.id)
    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)

    # Add creator
    db.add(ChatMember(chat_id=new_chat.id, user_id=current_user.id))
    db.commit()
    return new_chat

@router.post("/rooms/{chat_id}/members")
def add_chat_member(chat_id: int, member: ChatMemberAdd, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if chat exists and current user is in it
    room = db.query(Chat).filter(Chat.id == chat_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Chat room not found")
    
    # Ensure user is authorized to add members (creator/member of room)
    is_member = db.query(ChatMember).filter(ChatMember.chat_id == chat_id, ChatMember.user_id == current_user.id).first()
    if not is_member and current_user.role.role_name != "IT Administrator":
        raise HTTPException(status_code=403, detail="Not authorized to add members")

    # Add member
    already_member = db.query(ChatMember).filter(ChatMember.chat_id == chat_id, ChatMember.user_id == member.user_id).first()
    if not already_member:
        db.add(ChatMember(chat_id=chat_id, user_id=member.user_id))
        db.commit()
    return {"msg": "Member added successfully"}

@router.post("/", response_model=MessageResponse)
def send_message(msg: MessageCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    encrypted_content = encrypt_message(msg.content)
    chat_id = msg.chat_id

    # If receiver_id is provided, find/create direct chat
    if not chat_id and msg.receiver_id:
        direct_chat = find_or_create_direct_chat(db, current_user.id, msg.receiver_id)
        chat_id = direct_chat.id

    if not chat_id:
        raise HTTPException(status_code=400, detail="Either chat_id or receiver_id must be provided")

    # Verify membership
    is_member = db.query(ChatMember).filter(ChatMember.chat_id == chat_id, ChatMember.user_id == current_user.id).first()
    if not is_member:
        raise HTTPException(status_code=403, detail="Not a member of this chat room")

    db_msg = Message(
        chat_id=chat_id,
        sender_id=current_user.id,
        encrypted_message=encrypted_content
    )
    db.add(db_msg)
    db.commit()
    db.refresh(db_msg)

    return MessageResponse(
        id=db_msg.id,
        chat_id=chat_id,
        sender_id=db_msg.sender_id,
        content=msg.content,
        attachment_url=db_msg.attachment_url,
        edited=db_msg.edited,
        created_at=db_msg.created_at
    )

@router.get("/rooms/{chat_id}/messages", response_model=List[MessageResponse])
def get_room_messages(chat_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Verify membership
    is_member = db.query(ChatMember).filter(ChatMember.chat_id == chat_id, ChatMember.user_id == current_user.id).first()
    if not is_member and current_user.role.role_name != "IT Administrator":
        raise HTTPException(status_code=403, detail="Not authorized to access messages in this chat")

    messages = db.query(Message).filter(Message.chat_id == chat_id).order_by(Message.created_at.asc()).all()
    response = []
    for m in messages:
        try:
            content = decrypt_message(m.encrypted_message)
        except Exception:
            content = "[Encrypted Content]"
        response.append(MessageResponse(
            id=m.id,
            chat_id=m.chat_id,
            sender_id=m.sender_id,
            content=content,
            attachment_url=m.attachment_url,
            edited=m.edited,
            created_at=m.created_at
        ))
    return response

@router.get("/{user_id}", response_model=List[MessageResponse])
def get_messages(user_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Legacy direct message support
    direct_chat = find_or_create_direct_chat(db, current_user.id, user_id)
    return get_room_messages(direct_chat.id, current_user, db)
