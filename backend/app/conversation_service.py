from .models import Conversation, Message
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timezone

def create_conversation(db: Session, title: str):
    conversation = Conversation(title = title)

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation

def get_conversations(db: Session):
    conversations_list = (
                db.query(Conversation)
                .order_by(desc(Conversation.updated_at))
                .all()                  
            )
    return conversations_list

def get_conversation(db: Session, conversation_id: int):
    conversation = (
                db.query(Conversation)
                .filter(Conversation.id == conversation_id)
                .first()                 
            )
    return conversation

def delete_conversation(db: Session, conversation_id: int):
    conversation = get_conversation(db, conversation_id)
    if(conversation):
        db.delete(conversation)
        db.commit()
        return True

    return False

def add_message(db: Session, conversation_id: int, role: str, content: str):
    message = Message(
        conversation_id = conversation_id,
        role = role,
        content = content)

    conversation = get_conversation(db, conversation_id)

    if conversation:
        conversation.updated_at = datetime.now(timezone.utc)
    
    db.add(message)
    db.commit()
    db.refresh(message)

    return message

def get_messages(db: Session, conversation_id: int):
    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
        .all()                  
    )
    return messages
