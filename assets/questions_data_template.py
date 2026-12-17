# -*- coding: utf-8 -*-
"""题库数据结构示例。实际使用时由 scripts/extract_questions.py 自动生成。"""

QUESTIONS = [
    {
        "id": "1-1",
        "section": "基本运算",
        "title": "示例题目",
        "question": ["题干第一行", "题干第二行"],
        "code": [
            "x = int(input())",
            "print(x * 2)",
        ],
        "explain": ["讲解内容（可选）"],
    },
]

# 字段说明：
#   id      唯一编号，如 "2-3"
#   section 所属章节
#   title   题目标题（检索权重最高）
#   question 题干行列表
#   code    完整可运行代码行列表（含 Begin/End 之外的测试主程序）
#   explain 讲解行列表
