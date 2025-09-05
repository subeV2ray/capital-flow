from flask import Blueprint
from api.xml import views

# 注册蓝图
XmlBlueprint: Blueprint = Blueprint('xml', __name__)


def get_tag_info(tag):
    return views.XmlTagTree(tag=tag, attrs={}, children=[]).get_tag_info()


def get_tag_list(doc_name):
    return views.XmlTagTree(tag=doc_name, attrs={}, children=[]).get_tag_list()


def get_file_name_list():
    return views.XmlTagTree(tag=None, attrs={}, children=[]).get_file_name_list()


# 使用URL参数
XmlBlueprint.add_url_rule(
    rule="/xml/info/<tag>",
    endpoint='xml_info',
    view_func=get_tag_info,
    methods=['GET']
)

XmlBlueprint.add_url_rule(
    rule="/xml/tree/<doc_name>",
    endpoint='xml_tree',
    view_func=get_tag_list,
    methods=['GET']
)

XmlBlueprint.add_url_rule(
    rule="/xml/file_name_list",
    endpoint='xml_file_name_list',
    view_func=get_file_name_list,
    methods=['GET']
)

def register_routes(app):
    app.register_blueprint(XmlBlueprint)
