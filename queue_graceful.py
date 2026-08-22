# 三种停止方式
import asyncio

async def worker(q,name,mode):
    while True:
        item = await q.get()
        # 方式一：哨兵退出
        if item is None:
            q.task_done()
            print(f"[{name}] 收到哨兵,下班")
            break
        # 方式2 任务本身说做完了
        if item == "exit":  # 是否退出
            q.task_done()
            break
        print(f"[{name}] 处理：{item}")
        await asyncio.sleep(0.2)
        q.task_done()
# 方式三 jion 等待所有任务处理完
async def main():
    q = asyncio.Queue() # 创建一个异步对象 也就是他俩之间的传送带
    tasks = [asyncio.create_task(worker(q, f"w{i}", "sentinel")) for i in range(2)]   # 循环两次 即w0 w1 他后边的参数是停止模式 在这里算是死参数
    for i in range(1, 5):
        await q.put(f"任务{i}") # w0w1 交替工作休息0.2 秒
    for _ in range(2):
        await q.put(None)  # 下发两个空任务 提醒该下班了
    await q.join() # 完成main的6个任务 才继续往下走
    await asyncio.gather(*tasks)  # 这里就是task_w0 task_w1
    print("所有worker 已经优雅退出")

asyncio.run(main())




















