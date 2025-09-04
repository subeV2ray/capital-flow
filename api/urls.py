# -*- coding: utf-8 -*- 
"""
========================================================================================================================
@file: __init__
@Author: mengying
@email: 652044581@qq.com
@date: 2023/3/7 13:45
@desc: 
========================================================================================================================
"""
from api.xml import urls as xmlUri

from flask import Flask


def register_blueprint(app: Flask):
    app.register_blueprint(xmlUri.XmlBlueprint)
