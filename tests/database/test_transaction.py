async def test_transaction_commit(test_connection):
    async with test_connection as conn:
        async with await conn.begin_transaction() as tx:
            cursor = await conn.cursor()
            await cursor.execute("CREATE TEMP TABLE test_table (id INT)")
            await cursor.close()

        cursor = await conn.cursor()
        result = await cursor.execute(
            "SELECT COUNT(*) FROM information_schema.tables WHERE table_name = 'test_table'"
        )
        row = await result.fetchone()
        assert row[0] > 0
        await cursor.close()


async def test_transaction_rollback(test_connection_factory):
    try:
        async with await test_connection_factory.create_connection() as conn:
            async with await conn.begin_transaction() as tx:
                cursor = await conn.cursor()
                await cursor.execute("CREATE TEMP TABLE test_table (id INT)")
                await cursor.close()
                raise ValueError("Test error")
    except ValueError:
        pass

    async with await test_connection_factory.create_connection() as conn:
        cursor = await conn.cursor()
        result = await cursor.execute(
            "SELECT COUNT(*) FROM information_schema.tables WHERE table_name = 'test_table'"
        )
        row = await result.fetchone()
        assert row[0] == 0
        await cursor.close()


