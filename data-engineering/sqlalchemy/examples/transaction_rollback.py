from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, insert, select, func
def main() -> None:
    eng = create_engine("sqlite+pysqlite:///:memory:")
    md = MetaData(); t = Table("t", md, Column("id", Integer, primary_key=True), Column("v", String(10)))
    md.create_all(eng)
    with eng.connect() as conn:
        trans = conn.begin()
        conn.execute(insert(t), {"v": "x"})
        trans.rollback()
        n = conn.execute(select(func.count()).select_from(t)).scalar_one()
    print(n); assert n == 0; print("PASS")
if __name__ == "__main__": main()
