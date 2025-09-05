from flask import jsonify

from api.coreT import HTTPMethodView
from api.services.xml_tag_name import main as tag_info, file_name_list
from api.services.xml_list import main as tag_list


class XmlTagTree(HTTPMethodView):
    def __init__(self, tag=None, attrs=None, children=None):
        self.children = children or []
        self.tag = tag
        self.attrs = attrs or {}

    def get_tag_info(self):
        return tag_info(self.tag)  # 返回Flask响应
        # return jsonify(tag_list(self.tag))  # 返回Flask响应

    def get_tag_list(self):
        return tag_list(self.tag)

    def get_tag_trans(self):
        return tag_trans(self.tag)

    def get_file_name_list(self):
        return file_name_list()

    def save_xml(self, path):
        pass


default_tag_tree = XmlTagTree(tag='ProductResults')
