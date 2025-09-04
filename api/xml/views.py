from flask import jsonify

from api.coreT import HTTPMethodView
from api.services.xml_list import main


class XmlTagTree(HTTPMethodView):
    def __init__(self, tag='product', attrs=None, children=None):
        self.children = children or []
        self.tag = tag
        self.attrs = attrs or {}

    def tag_tree(self):
        return jsonify(main(self.tag))  # 返回Flask响应

    def save_xml(self, path):
        pass


default_tag_tree = XmlTagTree(tag='ProductResults')
