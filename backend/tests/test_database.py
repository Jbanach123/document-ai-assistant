from app.database import SessionLocal, Base, engine
from app.models import Conversation, Message


def test_create_conversation_with_messages():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        conversation = Conversation(title="Test conversation")

        message1 = Message(
            role="user",
            content="What is machine learning?"
        )

        message2 = Message(
            role="assistant",
            content="Machine learning is a branch of AI."
        )

        conversation.messages.append(message1)
        conversation.messages.append(message2)

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        assert conversation.id is not None
        assert len(conversation.messages) == 2
        assert conversation.messages[0].role == "user"
        assert conversation.messages[1].role == "assistant"

        saved_conversation = (
            db.query(Conversation)
            .filter(Conversation.id == conversation.id)
            .first()
        )
        
        print(saved_conversation.messages)
        
        for message in saved_conversation.messages:
            print(f"{message.role}: {message.content}")

    finally:
        db.close()