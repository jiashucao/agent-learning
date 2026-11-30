import asyncio

async def task1():
    await asyncio.sleep(5)
    print("hello")

async def task2():
    await asyncio.sleep(10)
    print("world")

async def main():
    await asyncio.gather(task1(), task2())


asyncio.run(main())