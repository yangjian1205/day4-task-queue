# queue_worker.py —— 1 个生产者 + 3 个 worker 并发翻译评论（真实调 DeepSeek）
import asyncio
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

# 绝对路径加载 .env（D3 验证过的方案，别复制文件）
load_dotenv(dotenv_path=r"E:\agent-learning\day1-first-llm\.env")

client = AsyncOpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
    timeout=30.0,
)

# 10 条英文评论（要翻译的任务）
REVIEWS = [
    "The quality is great for the price.",
    "Shipping was faster than expected.",
    "The mat has a strong smell.",
    "Works perfectly, very satisfied.",
    "The mirror light stopped working.",
    "Packaging was damaged on arrival.",
    "Easy to install and use.",
    "Not as durable as advertised.",
    "Good value, would recommend.",
    "The hooks are too small for my door.",
]

# 消费者：从队列取一条评论，翻译，写回结果字典
async def worker(q, results, name):
    while True:
        item = await q.get()          # 等任务
        if item is None:              # 哨兵：没活了，下班
            q.task_done()
            break
        idx, review = item
        try:
            resp = await client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "把英文评论翻译成自然的中文，只输出译文。"},
                    {"role": "user", "content": review},
                ],
            )
            results[idx] = resp.choices[0].message.content.strip()
            print(f"[{name}] 完成 #{idx}")
        except Exception as e:
            results[idx] = f"翻译失败: {type(e).__name__}"
            print(f"[{name}] #{idx} 失败: {type(e).__name__}")
        finally:
            q.task_done()             # 无论成败都要"记账"

# 生产者：把所有任务放进去，然后放 3 个哨兵（每个 worker 一个）
async def producer(q, worker_count):
    for i, review in enumerate(REVIEWS, 1):
        await q.put((i, review))
    for _ in range(worker_count):
        await q.put(None)             # 哨兵：告诉 worker 们"活干完了"

async def main():
    q = asyncio.Queue()   # 这里属于建立任务传送带
    results = {}  # 建成绩单
    WORKERS = 3         # 3 个并发 worker = 同时 3 个请求

    # 用 TaskGroup 启动 3 个常驻 worker（D3 学的就用上了）
    async with asyncio.TaskGroup() as tg:
        for i in range(WORKERS):
            tg.create_task(worker(q, results, f"worker{i+1}"))
        await producer(q, WORKERS)    # 生产完任务（注意：不能提前退出 TaskGroup）

    # 全部结束后按顺序打印结果
    print("\n===== 翻译结果 =====")
    for i in range(1, len(REVIEWS)+1):
        print(f"#{i} {results.get(i, '(缺)')}")

asyncio.run(main())





