"""Pipe 双工：父子来回传消息。"""
from multiprocessing import Pipe, Process


def child(conn) -> None:
    msg = conn.recv()
    conn.send(f"echo:{msg}")
    conn.close()


def main() -> None:
    parent_conn, child_conn = Pipe(duplex=True)
    p = Process(target=child, args=(child_conn,))
    p.start()
    child_conn.close()
    parent_conn.send("ping")
    resp = parent_conn.recv()
    parent_conn.close()
    p.join(timeout=5)
    print(f"resp={resp}")
    assert resp == "echo:ping"
    print("PASS")


if __name__ == "__main__":
    main()

