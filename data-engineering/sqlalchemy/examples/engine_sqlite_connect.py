from sqlalchemy import create_engine, text
def main() -> None:
    eng = create_engine("sqlite+pysqlite:///:memory:")
    with eng.connect() as conn:
        n = conn.execute(text("SELECT 1")).scalar_one()
    print(n); assert n == 1; print("PASS")
if __name__ == "__main__": main()
