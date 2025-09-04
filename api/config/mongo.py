from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import os


class MongoConfig:
    # MongoDB连接配置
    MONGO_HOST = os.getenv('MONGO_HOST', '127.0.0.1')
    MONGO_PORT = int(os.getenv('MONGO_PORT', 27017))
    MONGO_DB = os.getenv('MONGO_DB', 'capital—flow')  # 注意这里可能有特殊字符
    MONGO_USERNAME = os.getenv('MONGO_USERNAME', "admin")
    MONGO_PASSWORD = os.getenv('MONGO_PASSWORD', "990916")
    MONGO_URI = os.getenv('MONGO_URI', None)  # 如果使用MongoDB Atlas或其他云服务

    @classmethod
    def print_config(cls):
        print(f"MONGO_HOST: {cls.MONGO_HOST}")
        print(f"MONGO_PORT: {cls.MONGO_PORT}")
        print(f"MONGO_DB: {cls.MONGO_DB}")
        print(f"MONGO_USERNAME: {cls.MONGO_USERNAME}")
        print(f"MONGO_PASSWORD: {'*' * len(cls.MONGO_PASSWORD) if cls.MONGO_PASSWORD else None}")
        print(f"MONGO_URI: {cls.MONGO_URI}")


def get_mongo_client():
    """
    创建并返回MongoDB客户端实例
    """
    try:
        # 打印配置信息用于调试
        MongoConfig.print_config()

        # 如果提供了MONGO_URI，优先使用URI方式连接
        if MongoConfig.MONGO_URI:
            print(f"使用MONGO_URI连接: {MongoConfig.MONGO_URI}")
            client = MongoClient(MongoConfig.MONGO_URI)
        else:
            # 使用传统方式连接
            if MongoConfig.MONGO_USERNAME and MongoConfig.MONGO_PASSWORD:
                # 如果有用户名和密码
                print(f"使用认证连接: {MongoConfig.MONGO_HOST}:{MongoConfig.MONGO_PORT}")
                client = MongoClient(
                    host=MongoConfig.MONGO_HOST,
                    port=MongoConfig.MONGO_PORT,
                    username=MongoConfig.MONGO_USERNAME,
                    password=MongoConfig.MONGO_PASSWORD
                )
            else:
                # 无认证连接
                print(f"使用无认证连接: {MongoConfig.MONGO_HOST}:{MongoConfig.MONGO_PORT}")
                client = MongoClient(
                    host=MongoConfig.MONGO_HOST,
                    port=MongoConfig.MONGO_PORT
                )

        # 测试连接
        client.admin.command('ping')
        print("MongoDB连接成功")
        return client

    except ConnectionFailure as e:
        print(f"MongoDB连接失败: {e}")
        raise
    except Exception as e:
        print(f"连接MongoDB时发生错误: {e}")
        raise


def get_database():
    """
    获取数据库实例
    """
    client = get_mongo_client()
    return client[MongoConfig.MONGO_DB]


if __name__ == "__main__":
    try:
        # 获取数据库连接
        db = get_database()
        print(f"成功连接到数据库: {db.name}")

        # 可以在这里进行数据库操作测试
        # collection = db['test_collection']
        # collection.insert_one({"test": "data"})

    except Exception as e:
        print(f"操作失败: {e}")
