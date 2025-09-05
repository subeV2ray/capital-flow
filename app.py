# 导入所需的模块
import logging

from flask import Flask
from flask_cors import CORS

from api.config.mongo import get_database
from api.controllers.get_xml_tag_info import get_xml_tag_info_bp
from api.controllers.get_xml_tag_list import get_xml_tag_list_bp
from api.urls import register_blueprint


def create_app():
    # 创建一个Flask应用实例
    app = Flask(__name__)

    register_blueprint(app)

    # 配置跨域支持
    CORS(app)

    # 注册蓝图
    app.register_blueprint(get_xml_tag_info_bp)
    app.register_blueprint(get_xml_tag_list_bp)

    # 初始化MongoDB连接
    try:
        app.mongo_db = get_database()
        print("MongoDB初始化成功")
    except Exception as e:
        app.mongo_db = None
        raise e

    return app


# 确保只有在直接运行此脚本时才启动应用
if __name__ == '__main__':
    logging.log(logging.INFO, "启动应用...")
    # 启动应用，并开启调试模式以便查看错误
    create_app()
