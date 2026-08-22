# day4-task-queue

asyncio.Queue 生产者-消费者模式：用任务队列解耦「任务产生」和「任务处理」，多个 worker 并发消费——这是「Agent 同时服务多个并发用户请求」的核心雏形。

## 三个 Demo

| 文件 | 内容 | 核心知识点 |
|---|---|---|
| `queue_demo.py` | 生产者放 5 个任务，消费者逐个取走处理 | `put` / `get` 基础流程，消费者 `while True` 常驻等活 |
| `queue_work.py` | 1 个生产者放 10 条翻译任务，3 个 worker 并发消费（真实调用 DeepSeek API） | 多 worker 并发、`create_task` 常驻启动、结果按序收集 |
| `queue_graceful.py` | 三种停止 worker 方式对比 | 哨兵优雅退出 + `task_done()` 记账 + `join()` 等账清 + `gather` 收尸 |

## 核心机制

