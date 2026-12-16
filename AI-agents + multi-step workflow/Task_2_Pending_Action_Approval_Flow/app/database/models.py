
from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime, timezone

from app.database.database import Base


class PendingAction(Base):

    __tablename__ = "pending_actions"

    # Unique action ID
    id = Column(Integer, primary_key=True, index=True)

    # Agent execution ID
    run_id = Column(String, nullable=False, index=True)

    # Tool selected by the agent
    tool = Column(String, nullable=False)

    # Tool arguments stored as JSON text
    args = Column(Text, nullable=False)

    # Current action status
    status = Column(
        String,
        nullable=False,
        default="PENDING"
    )

    # Action creation time
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Result after approval and execution
    result = Column(Text, nullable=True)
