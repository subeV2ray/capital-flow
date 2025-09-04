from flask import Blueprint, request

from api.services.xml_list import main

get_xml_tag_list_bp = Blueprint('get_xml_tag_list', __name__)


@get_xml_tag_list_bp.route('/xml-tag-list', methods=['GET'])
def xml_list():
    # 从查询参数中获取name
    name = request.args.get('name')
    return main(name), 200
