from graphviz import Digraph

dot = Digraph('local_knowledge_base', format='png')
dot.attr(rankdir='LR')  # 左到右布局
dot.attr('node', fontsize='16')  # 字体更大
dot.attr('graph', dpi='200')  # 高清输出

# 用户层
dot.node('Console', '用户控制台\n（知识管理）', shape='box', style='filled', fillcolor='#ffefc1')
dot.node('Agent', '智能体框架\n（Agent）', shape='box', style='filled', fillcolor='#d5f5e3')
dot.node('Log', '交互日志\n（调用记录）', shape='box', style='filled', fillcolor='#f8c471')

# 本地知识库（边缘端）
dot.node('LocalKB', '本地知识库\n（边缘部署）', shape='box', style='filled', fillcolor='#aed6f1')
dot.node('VectorDB', '向量数据库\n（FAISS / Milvus）', shape='component', style='filled', fillcolor='#85c1e9')
dot.node('Storage', '元数据存储\n（JSON / SQLite）', shape='component', style='filled', fillcolor='#aed6f1')

# 云端知识库（可选）
dot.node('CloudKB', '云端知识库\n（托管服务）', shape='box', style='filled', fillcolor='#f9e79f')
dot.node('CloudAPI', '远程API接口\n（REST / gRPC）', shape='component', style='filled', fillcolor='#f7dc6f')

# 连接线
dot.edge('Console', 'Agent', label='发起知识操作请求')
dot.edge('Agent', 'LocalKB', label='调用本地知识接口')
dot.edge('Agent', 'CloudAPI', label='调用云端API（如需）')
dot.edge('CloudAPI', 'CloudKB', label='远程存取')
dot.edge('LocalKB', 'VectorDB', label='嵌入查询/写入')
dot.edge('LocalKB', 'Storage', label='增删改查元数据')
dot.edge('Agent', 'Log', label='记录交互内容')

# 子图分区：便于阅读（虚线框）
with dot.subgraph(name='cluster_local') as c:
    c.attr(label='边缘端知识库部署')
    c.attr(style='dashed')
    c.node('LocalKB')
    c.node('VectorDB')
    c.node('Storage')

with dot.subgraph(name='cluster_cloud') as c:
    c.attr(label='云端知识库托管')
    c.attr(style='dashed')
    c.node('CloudKB')
    c.node('CloudAPI')

# 生成文件
dot.render('knowledge_base_flow', cleanup=False)
print(dot.source)
