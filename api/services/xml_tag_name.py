import json
import os.path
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


def file_name_list():
    """
    获取MongoDB中所有文档的document_name列表
    """
    db = current_app.mongo_db
    if db is None:
        raise Exception("MongoDB连接未初始化")

    # 选择xml_data集合
    collection = db['xml_data']

    # 查询所有文档的document_name字段
    documents = collection.find({}, {'document_name': 1, '_id': 0})

    # 提取document_name值
    file_names = [doc['document_name'] for doc in documents if 'document_name' in doc]

    return file_names


def insert_xml_data_to_mongo(doc_name):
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
        'document_name': os.path.basename(doc_name),
        'created_at': datetime.utcnow()
    }

    collection.insert_one(document)

mapping_data = {
    'Document': '文档',
    'Product': '产品',
    'BsicInf': '基本信息',
    'Id': '身份识别',
    'EntId': '实体身份',
    'EntIdCode': '实体身份代码',
    'EntIdTp': '实体身份类型',
    'EntNm': '实体名称',
    'FinAcctLSD': '财务账户最近对账单日期',
    'PdctHdr': '产品头部信息',
    'PdctBsicInf': '产品基本信息',
    'EntCertTp': '实体认证类型',
    'FormTm': '表单时间',
    'InstnTp': '机构类型',
    'PdctTp': '产品类型',
    'PdctVrsn': '产品版本',
    'ProvideDt': '提供日期',
    'PmtCdtInf': '支付与信用信息',
    'AgtTx': '代理交易',
    'AgtTxCounts': '代理交易笔数',
    'CptlPrfl': '资金状况',
    'CptCash': '资金现金',
    'CptCashCounts': '资金现金笔数',
    'CptCashDtls': '资金现金明细',
    'CcyTp': '货币类型',
    'DpstAmt': '存款金额',
    'DpstTxs': '存款交易笔数',
    'NetgRate': '净额比率',
    'OcrdTm': '发生时间',
    'WdrwAmt': '取款金额',
    'WdrwTxs': '取款交易笔数',
    'CptStat': '资金报表',
    'CptStatCounts': '资金报表笔数',
    'CptStatDtls': '资金报表明细',
    'DalyAvrgOfMnth': '月日均',
    'EndofMnth': '月末',
    'ExpndtrAmt': '支出金额',
    'ExpndtrTxs': '支出交易笔数',
    'IncmAmt': '收入金额',
    'IncmTxs': '收入交易笔数',
    'DataLabl': '数据标签',
    'InstnTx': '机构交易',
    'InstnTxCounts': '机构交易笔数',
    'IntraAgtTx': '内部代理交易',
    'IntraAgtTxCounts': '内部代理交易笔数',
    'IntraAgtTxDtls': '内部代理交易明细',
    'TradTp': '交易类型',
    'TxTp': '交易类别',
    'OthrTx': '其他交易',
    'BiggestAmt': '最大金额',
    'BiggestAmtCounts': '最大金额交易笔数',
    'BiggestAmtDtls': '最大金额明细',
    'DvdAmtRgn': '金额区间分布',
    'DvdAmtRgnCounts': '金额区间分布笔数',
    'DvdAmtRgnDtls': '金额区间分布明细',
    'AmtRgn': '金额区间',
    'ExpndtrContraCounts': '支出对方户数',
    'IncmContraCounts': '收入对方户数',
    'OthrInstnTxCounts': '其他机构交易笔数',
    'OthrInstnTxDtls': '其他机构交易明细',
    'TxnlCncntrtn': '交易集中度',
    'TxnlCncntrtnCounts': '交易集中度笔数',
    'TxnlCncntrtnDtls': '交易集中度明细',
    'CtrPty': '交易对手',
    'TxnlDstrbtn': '交易分布',
    'TxnlDstrbtnCounts': '交易分布笔数',
    'TxnlDstrbtnDtls': '交易分布明细',
    'AvrgIncmAmt': '平均收入金额',
    'CtrPtiesCountsOfExpndtr': '支出对方户数',
    'CtrPtiesCountsOfIncm': '收入对方户数',
    'TxnlStability': '交易稳定性',
    'TxnlStabilityCounts': '交易稳定性笔数',
    'TxnlStabilityDtls': '交易稳定性明细',
    'AbovOneCtrPtiesCountsOfExpndtr': '支出交易大于一户交易对手笔数',
    'AbovOneCtrPtiesCountsOfIncm': '收入交易大于一户交易对手笔数',
    'TxnlTrend': '交易趋势',
    'TxnlTrendCounts': '交易趋势笔数',
    'TxnlTrendDtls': '交易趋势明细',
    'Fltg': '浮动',
    'MnthsCountsOfExpndtr': '支出月份数',
    'MnthsCountsOfIncm': '收入月份数',
    'TxnlTrnvrRate': '交易周转率',
    'TxnlTrnvrRateCounts': '交易周转率笔数',
    'TxnlTrnvrRateDtls': '交易周转率明细',
    'SameEnTx': '同一实体交易',
    'SameEnTxCounts': '同一实体交易笔数',
    'ThrdPtyTx': '第三方交易',
    'ThrdPtyTxCounts': '第三方交易笔数',
    'ProductAddtnInfo': '产品附加信息',
    'IsFinAcctClosed': '财务账户是否已关闭',
    'IsObjct': '是否是目标',
    'IsStmt': '是否是报表',
    'QryID': '查询ID',
    'ProductResults': '产品结果',
    'FbMsg': '反馈信息',
    'OrgCode': '原始代码',
    'OrgQryID': '原始查询ID'
}
def add_trans():
    db = get_database()
    db['mapping_data'].insert_many([
        {'tag': tag, 'translation': translation}
        for tag, translation in mapping_data.items()
    ])

if __name__ == '__main__':
    add_trans()

# if __name__ == '__main__':
#     insert_xml_data_to_mongo(input('请输入XML文件名: '))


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
