# TASKS：multiprocessing

SCOPE：标准库 multiprocessing；CPU 本地，不访问外网。

## 进程生命周期
- ✅ Process start/join → `process-start-join`
- ✅ Pool.map → `process-pool-map`
- ✅ Pool.starmap → `pool-starmap`
- ✅ terminate 超时 → `process-timeout-kill`

## IPC / 共享
- ✅ Queue → `queue-ipc`
- ✅ Pipe → `pipe-bidirectional`
- ✅ Value+Lock → `shared-value-lock`
- ✅ Manager.dict → `manager-dict`

## 流式
- ✅ imap_unordered → `imap-unordered`

## 未覆盖
- ⬜ shared_memory
- ⬜ ProcessPoolExecutor（见 concurrent.futures）

调研日期：2026-12-14

