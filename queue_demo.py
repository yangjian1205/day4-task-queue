# queue_demo 队列最基础 生产者放 消费者取
import asyncio
async def producer(q):
    # 生产5个任务(数字)，放进列队
    for i in range(1,6):
        print(f"生产者放入：任务{i}")
        await q.put(i) # 把任务放进列队 
        await asyncio.sleep(0.2) # 停留0.2秒

async def consumer(q):
    # 消费：不断从队列中取，取到就处理
    while True:
        item = await q.get() # 负责处理任务的角色
        print(f"消费者拿到：任务{item}")
        await asyncio.sleep(0.3)  # 模拟处理耗时
        q.task_done()  # 告诉队列：这个处理完了


async def main():
    q = asyncio.Queue()
    # 消费者是常驻的 用create_task 启动 不等他结束
    consumer_task = asyncio.create_task(consumer(q))
    await producer(q)              # 生产者跑完
    await q.join()                 # 等队列里所有任务都 task_done
    consumer_task.cancel()         # 队列空了，让消费者下班（强制取消）
    print("全部处理完毕")

asyncio.run(main())























