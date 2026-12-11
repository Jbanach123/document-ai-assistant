from app.database import SessionLocal, Base, engine
from app.models import Conversation, Message
from app.conversation_service import (
    create_conversation,
    get_conversations,
    get_conversation,
    delete_conversation,
    add_message,
    get_messages
)



def test_create_conversation():
    db = SessionLocal()
    
    try:
        
        conversation = create_conversation(db, title="Test conversation")

        assert conversation.id is not None
        assert conversation.title == "Test conversation"
        
    finally:
        db.close()

def test_get_conversations():
    db = SessionLocal()

    try:
        first = create_conversation(db, title="First Test conversation")
        second = create_conversation(db, title="Second Test conversation")


        conversations_list = get_conversations(db)

        assert conversations_list[0].id == second.id
        assert conversations_list[1].id == first.id


    finally:
        db.close()

def test_get_conversation():
    db = SessionLocal()

    try:

        conversation = create_conversation(db, "Test Conversation")
        taken_conversation = get_conversation(db, conversation.id)
        assert taken_conversation
        assert conversation.id == taken_conversation.id
        not_found = get_conversation(db, -1)
        assert not_found is None


    finally:
        db.close()


def test_delete_conversation():
    db = SessionLocal()

    try:

        conversation = create_conversation(db, "Test Conversation")
        assert delete_conversation(db, conversation.id) is True
        assert get_conversation(db, conversation.id) is None
        assert delete_conversation(db, -1) == False
        
    finally:
        db.close()

def test_add_message():
    db = SessionLocal()

    try:
        conversation = create_conversation(db, "Test Conversation")

        message = add_message(
            db,
            conversation_id=conversation.id, 
            role="assistant", 
            content="Test Message")

        assert message.id is not None
        assert message.conversation_id == conversation.id
        assert message.role == "assistant"
        assert message.content == "Test Message"

        db.refresh(conversation)
        assert len(conversation.messages) == 1
        
    finally:
        db.close()

def test_get_messages():
    db = SessionLocal()

    try:
        conversation = create_conversation(db, "Test Conversation")

        first = add_message(
            db,
            conversation_id=conversation.id, 
            role="user", 
            content="Test Message")
        second = add_message(
            db,
            conversation_id=conversation.id, 
            role="assistant", 
            content="Test Answer")

        messages = get_messages(db, conversation.id)
        assert len(messages) == 2
        assert messages[0].content == first.content
        assert messages[1].content == second.content

        
    finally:
        db.close()