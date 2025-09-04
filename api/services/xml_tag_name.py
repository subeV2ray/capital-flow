import json
from datetime import datetime

from flask import current_app

from api.config.mongo import get_database


# 根据名称来获取XML元素及其子元素
def xml_to_dict(element):
    """
    将XML元素及其子元素转换为字典
    """
    # 如果元素没有子元素，则直接返回其文本内容
    if len(element) == 0:
        return element.text

    # 如果有子元素，则递归处理
    result = {}
    for child in element:
        child_data = xml_to_dict(child)
        # 处理同名标签（转换为列表）
        if child.tag in result:
            if not isinstance(result[child.tag], list):
                result[child.tag] = [result[child.tag]]
            result[child.tag].append(child_data)
        else:
            result[child.tag] = child_data

    # 添加属性
    if element.attrib:
        result['@attributes'] = element.attrib

    return result


def filter_by_tag(data, tag_name):
    """
    根据标签名筛选数据
    """
    results = []

    def search_recursive(obj, target_tag):
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key == target_tag:
                    results.append(value)
                elif isinstance(value, (dict, list)):
                    search_recursive(value, target_tag)
        elif isinstance(obj, list):
            for item in obj:
                search_recursive(item, target_tag)

    search_recursive(data, tag_name)
    return results


def main(tag_name):
    """
       从MongoDB获取数据并处理
       """
    global root, xml_dict
    try:
        # 从Flask应用上下文中获取MongoDB连接
        db = current_app.mongo_db

        if db is None:
            raise Exception("MongoDB连接未初始化")

        # 假设数据存储在名为 'xml_data' 的集合中
        collection = db['xml_data']

        # 从MongoDB获取XML数据（假设存储为字符串）
        # 你可以根据实际存储结构调整查询
        document = collection.find_one({})

        if document is None:
            raise Exception("MongoDB中未找到XML数据")

        # 假设XML数据存储在 'xml_content' 字段中
        # 如果你存储的是已解析的数据结构，可以直接使用
        if 'xml_data' in document:
            # 如果存储的是XML字符串，需要解析
            import xml.etree.ElementTree as ET
            root = ET.fromstring(document['xml_data'])
        elif 'parsed_data' in document:
            # 如果存储的是已解析的数据结构
            xml_dict = document['parsed_data']
        else:
            raise Exception("MongoDB文档中未找到有效的XML数据")

        # 如果是从XML字符串解析的，则转换为字典
        if 'xml_data' in document:
            xml_dict = {root.tag: xml_to_dict(root)}

        # 根据标签名筛选数据
        filtered_data = filter_by_tag(xml_dict, tag_name)
        return json.dumps(filtered_data, indent=2, ensure_ascii=False)

    except Exception as e:
        # 出错时的备用方案：从文件读取
        try:
            import xml.etree.ElementTree as ET
            tree = ET.parse('/doc/product.xml')
            root = tree.getroot()
            xml_dict = {root.tag: xml_to_dict(root)}
            filtered_data = filter_by_tag(xml_dict, tag_name)
            return json.dumps(filtered_data, indent=2, ensure_ascii=False)
        except Exception as fallback_error:
            return json.dumps(
                {"error": f"无法从MongoDB或文件获取数据: {str(e)}; 备用方案也失败: {str(fallback_error)}"},
                indent=2, ensure_ascii=False)


# 插入数据到MongoDB的示例
def insert_xml_data_to_mongo():
    import xml.etree.ElementTree as ET

    db = get_database()
    collection = db['xml_data']

    # 解析XML文件
    tree = ET.parse('/Users/sube/PycharmProjects/capital-flow/doc/product.xml')
    root = tree.getroot()

    # 转换为字典
    xml_dict = {root.tag: xml_to_dict(root)}

    # 存储到MongoDB
    document = {
        'xml_content': ET.tostring(root, encoding='unicode'),
        'parsed_data': xml_dict,
        'created_at': datetime.utcnow()
    }

    collection.insert_one(document)

# if __name__ == '__main__':
#     insert_xml_data_to_mongo()
# if __name__ == '__main__':
#     tree = ET.parse('product.xml')
#     root = tree.getroot()
#
#     # 转换整个XML为字典
#     xml_dict = {root.tag: xml_to_dict(root)}
#
#     # 转换为JSON格式
#     json_output = json.dumps(xml_dict, indent=2, ensure_ascii=False)
#
#     # 示例：根据标签名筛选数据
#     # 假设你想筛选所有 'product' 标签的内容
#     tagName = input('输入需要筛选的内容: ')
#     filtered_data = filter_by_tag(xml_dict, tagName)
#     print(f"筛选结果: {json.dumps(filtered_data, indent=2, ensure_ascii=False)}")

# 保存完整JSON到文件
# with open('output.json', 'w', encoding='utf-8') as f:
#     #     f.write(json_output)
