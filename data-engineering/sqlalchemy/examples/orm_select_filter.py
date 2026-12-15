from sqlalchemy import String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    active: Mapped[bool] = mapped_column(default=True)
def main() -> None:
    eng = create_engine("sqlite+pysqlite:///:memory:"); Base.metadata.create_all(eng)
    with Session(eng) as s:
        s.add_all([User(name="Ada", active=True), User(name="Bob", active=False)]); s.commit()
        names = list(s.scalars(select(User.name).where(User.active.is_(True))))
    print(names); assert names == ["Ada"]; print("PASS")
if __name__ == "__main__": main()
