import asyncio
import selectors

from asyncio import WindowsSelectorEventLoopPolicy

from sqlalchemy import String
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from atguigu.common.settings import get_settings

engine = create_async_engine(
    url=get_settings().database_url,
    echo=False
)
sessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False
)
class Base(DeclarativeBase):
    print("根据需求加入一些关于数据库的基类配置")
    pass
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String)
    age: Mapped[int] = mapped_column(default=10)

    def __repr__(self) -> str:
        return f"<User(id={self.id}, name={self.name}, age={self.age})"
    # print(user)

async def crud_demo(session:AsyncSession):
    user = User(name="张三",age=10)
    session.add(user)
    await session.commit()
    print(user)

async def main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with sessionLocal() as session:
        await crud_demo(session)


if __name__ == "__main__":
    asyncio.run(main(), loop_factory=lambda: asyncio.SelectorEventLoop(selectors.SelectSelector()))
