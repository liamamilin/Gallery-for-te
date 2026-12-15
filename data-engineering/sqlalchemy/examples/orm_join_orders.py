from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    orders: Mapped[list["Order"]] = relationship(back_populates="user")
class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[int]
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped[User] = relationship(back_populates="orders")
def main() -> None:
    eng = create_engine("sqlite+pysqlite:///:memory:"); Base.metadata.create_all(eng)
    with Session(eng) as s:
        u = User(name="Ada", orders=[Order(amount=10), Order(amount=20)]); s.add(u); s.commit()
        amounts = [o.amount for o in s.get(User, 1).orders]
    print(amounts); assert amounts == [10, 20]; print("PASS")
if __name__ == "__main__": main()
