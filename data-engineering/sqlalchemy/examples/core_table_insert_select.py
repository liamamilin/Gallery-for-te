from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, insert, select
def main() -> None:
    eng = create_engine("sqlite+pysqlite:///:memory:")
    md = MetaData(); items = Table("items", md, Column("id", Integer, primary_key=True), Column("sku", String(20)))
    md.create_all(eng)
    with eng.begin() as conn:
        conn.execute(insert(items), {"sku": "A"})
        sku = conn.execute(select(items.c.sku)).scalar_one()
    print(sku); assert sku == "A"; print("PASS")
if __name__ == "__main__": main()
