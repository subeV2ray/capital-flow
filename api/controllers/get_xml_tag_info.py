# get_xml_tag_info.py
from flask import Blueprint, request, jsonify

from api.services.xml_list import main

get_xml_tag_info_bp = Blueprint('get_xml_tag_info', __name__)


@get_xml_tag_info_bp.route('/xml-tag-name', methods=['POST'])
def receive_data():
    # 确保请求的 Content-Type 是 application/json
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400

    try:
        data = request.json
        if "tagName" not in data:
            return jsonify({"error": "Missing 'tagName' in JSON data"}), 400

        tagName = data.get('tagName')

        s = main(tagName)
        return s, 200

    except Exception as e:
        return jsonify({"error": f"Invalid JSON format: {e}"}), 400

