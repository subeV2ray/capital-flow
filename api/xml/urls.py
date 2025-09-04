from flask import Blueprint
from api.xml import views

# 注册蓝图
XmlBlueprint: Blueprint = Blueprint('xml', __name__)

# 使用URL参数
XmlBlueprint.add_url_rule(
    rule="/xml/tree/<tag>",  # URL中包含tag参数
    view_func=lambda tag: views.XmlTagTree(tag=tag, attrs={}, children=[]).tag_tree(),
    methods=['GET']
)


def register_routes(app):
    app.register_blueprint(XmlBlueprint)
