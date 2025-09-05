import xml.etree.ElementTree as ET
import json

from flask import current_app


def get_tags_with_hierarchy(xml_file):
    """
    获取XML文件中所有标签名及其层级关系

    Args:
        xml_file (str): XML文件路径

    Returns:
        dict: 标签名及其层级关系的字典
    """
    tree = ET.parse(xml_file)
    root = tree.getroot()

    hierarchy = {}

    def build_hierarchy(element, parent_dict, level=0):
        tag = element.tag

        # 如果标签已存在，确保它在当前层级只被处理一次
        if tag not in parent_dict:
            parent_dict[tag] = {}

        # 递归处理子元素
        for child in element:
            build_hierarchy(child, parent_dict[tag], level + 1)

    # 从根元素开始构建层级结构
    hierarchy[root.tag] = {}
    for child in root:
        build_hierarchy(child, hierarchy[root.tag])

    return hierarchy


def get_tags_with_children(root):
    """
    获取每个标签及其直接子标签

    Args:
        root (Element): XML根元素

    Returns:
        dict: 每个标签及其直接子标签的字典
    """
    tag_children = {}

    def collect_children(element):
        tag = element.tag
        children = set()

        # 收集直接子标签
        for child in element:
            children.add(child.tag)

        # 如果标签已存在，合并子标签集合
        if tag in tag_children:
            tag_children[tag].update(children)
        else:
            tag_children[tag] = children

        # 递归处理子元素
        for child in element:
            collect_children(child)

    collect_children(root)

    # 将集合转换为排序列表
    result = {}
    for tag, children in tag_children.items():
        result[tag] = sorted(list(children))

    return result


def get_full_hierarchy(root):
    """
    获取完整的层级结构，包含路径信息，并将标签替换为翻译后的中文

    Args:
        root (Element): XML根元素

    Returns:
        dict: 包含完整层级结构和路径信息的字典（标签已翻译为中文）
    """

    def build_hierarchy_tree(element):
        """
        递归构建层级树结构，同时替换标签名为中文

        Args:
            element (Element): 当前XML元素

        Returns:
            dict: 当前元素的树形结构信息（标签已翻译为中文）
        """
        # 获取当前元素的所有直接子元素，按标签名分组
        children_dict = {}
        for child in element:
            if child.tag not in children_dict:
                children_dict[child.tag] = []
            children_dict[child.tag].append(child)

        # 构建当前节点的结构
        node_structure = {}

        # 处理每个标签的子元素
        for tag, children in children_dict.items():
            # 使用tag_trans函数获取翻译后的标签名
            try:
                translated_tag = tag_trans(tag)
            except:
                # 如果翻译失败，保持原标签名
                translated_tag = tag

            # 即使有多个同名元素，我们也只构建一次结构以避免重复
            # 只取第一个子元素来构建结构
            node_structure[translated_tag] = build_hierarchy_tree(children[0])

        return node_structure

    # 构建根节点（同样替换为中文标签名）
    try:
        root_translated_name = tag_trans(root.tag)
    except:
        # 如果翻译失败，保持原标签名
        root_translated_name = root.tag

    hierarchy = {
        root_translated_name: build_hierarchy_tree(root)
    }

    return hierarchy


def tag_trans(tag):
    data_ = current_app.mongo_db['mapping_data']
    return data_.find_one({'tag': tag})['translation']


def save_hierarchy_to_json(hierarchy_dict, output_file):
    """
    将层级关系保存到JSON文件

    Args:
        hierarchy_dict (dict): 层级关系字典
        output_file (str): 输出文件路径
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(hierarchy_dict, f, indent=2, ensure_ascii=False)


def save_hierarchy_as_text(hierarchy_dict, output_file):
    """
    将层级关系保存为文本文件

    Args:
        hierarchy_dict (dict): 层级关系字典
        output_file (str): 输出文件路径
    """

    def write_hierarchy(file_handle, hierarchy, level=0):
        indent = "  " * level
        for tag, children in hierarchy.items():
            file_handle.write(f"{indent}- {tag}\n")
            if children:  # 如果有子标签
                write_hierarchy(file_handle, children, level + 1)

    with open(output_file, 'w', encoding='utf-8') as f:
        write_hierarchy(f, hierarchy_dict)


def main(document_name=None):
    """
    从MongoDB获取指定名称的XML文档，然后筛选出所有标签（含层级关系）

    Args:
        document_name (str): 文档名称，默认为None（查询所有）

    Returns:
        str: JSON格式的结果，包含层级关系信息
    """
    try:
        xml_root = mongo_info(document_name)

        # 获取层级结构信息
        # direct_children = get_tags_with_children(xml_root)
        # unique_tags = get_all_unique_tags(xml_root)

        # 返回包含层级关系的详细信息
        return get_full_hierarchy(xml_root)
    except Exception as e:
        return json.dumps({
            "error": str(e)
        }, indent=2, ensure_ascii=False)
    except Exception as e:
        # 出错时的备用方案：从文件读取
        try:
            tree = ET.parse('/Users/sube/PycharmProjects/msca-capital-flow/doc/product.xml')
            root = tree.getroot()

            # 获取层级结构信息
            # hierarchical_tags = get_hierarchical_tags_list(root)
            full_hierarchy = get_full_hierarchy(root)
            direct_children = get_tags_with_children(root)

            return json.dumps({
                "document_name": "product.xml",
                # "hierarchical_list": hierarchical_tags,
                "direct_children": direct_children,
                "full_hierarchy": full_hierarchy
            }, indent=2, ensure_ascii=False)
        except Exception as fallback_error:
            return json.dumps({
                "error": f"无法从MongoDB或文件获取数据: {str(e)}",
                "fallback_error": str(fallback_error)
            }, indent=2, ensure_ascii=False)


def mongo_info(document_name):
    db = current_app.mongo_db
    if db is None:
        raise Exception("MongoDB连接未初始化")
    # 假设数据存储在名为 'xml_data' 的集合中
    collection = db['xml_data']
    # 根据文档名称获取XML数据
    if document_name is None:
        # 如果没有指定文档名称，获取第一条文档
        document = collection.find_one({})
    else:
        # 根据文档名称查询文档
        document = collection.find_one({"document_name": document_name})
    if document is None:
        raise Exception(f"MongoDB中未找到匹配的XML数据，文档名称: {document_name}")
    # 处理文档中的XML数据
    # 支持多种存储格式
    xml_root = None
    if 'xml_data' in document:
        # 如果存储的是XML字符串，需要解析
        xml_root = ET.fromstring(document['xml_data'])
    elif 'xml_content' in document:
        # 另一种可能的XML字符串字段名
        xml_root = ET.fromstring(document['xml_content'])
    elif 'parsed_data' in document:
        # 如果存储的是已解析的数据结构，需要转换回XML格式
        # 这种情况比较复杂，暂时不处理
        raise Exception("暂不支持已解析的数据结构")
    else:
        raise Exception("MongoDB文档中未找到有效的XML数据字段")
    return xml_root


# 测试代码
if __name__ == '__main__':
    # 查询特定文档的所有标签
    name = input("文件名: ")
    result = main(name + ".xml")
    print(result)

    # 查询默认文档的所有标签
    result = main()
    print(result)
