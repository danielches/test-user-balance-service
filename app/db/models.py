from sqlalchemy import Column, Integer, Numeric, UUID, CheckConstraint, ForeignKey, Enum, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
import uuid
from datetime import datetime, timedelta, timezone

Base = declarative_base()

class UserBalance(Base):
    __tablename__ = 'user_balance'

    user_id = Column(Integer, primary_key=True, index=True)
    current_balance = Column(Numeric(12,2), default=0, nullable=False )
    max_balance = Column(Numeric(12,2), default=0, nullable=False )
    version_id = Column(Integer, default=0, nullable=False)

    __table_args__ = (
        CheckConstraint('current_balance >= 0', name='non_negative_current'),
        CheckConstraint('max_balance >= current_balance', name='max_greater_than_current'),
        CheckConstraint('max_balance >= 0', name='non_negative_max'),
    )

    transaction = relationship('Transaction', backref='user_balance')

class Transaction(Base):
    __tablename__ = 'transaction'

    transaction_id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(Integer, ForeignKey('user_balance.user_id'), nullable=False)
    amount = Column(Numeric(12,2), nullable=False)
    status = Column(
        Enum('CREATED','COMMITED','ROLLED_BACK', name='tx_status'),
        default='CREATED',
        nullable=False
    )
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime, nullable=False)
    service_token = Column(String, nullable=False)

    user = relationship('User', back_populates='transactions')

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.expires_at = datetime.now(timezone.utc) + timedelta(
            seconds=kwargs.get('timeout', 3600)
        )