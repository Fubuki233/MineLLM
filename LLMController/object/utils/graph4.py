from graphviz import Digraph

# 创建一个有向图
dot = Digraph(comment='智能管家系统流程图', format='png')
dot.attr(rankdir='TB')  # Top to Bottom，竖式流程图

# 添加模块节点
dot.node('A', '用户指令获取模块')
dot.node('B', '本地知识库提取模块\n（大语言模型+RAG）')
dot.node('C', '用户需求分析模块\n（结合记忆流）')
dot.node('D', '任务规划与工具调度模块')
dot.node('E', '环境感知与交互模块')
dot.node('F', '任务执行结果反馈模块')

# 添加流程连接
dot.edge('A', 'B', label='提取任务相关知识')
dot.edge('B', 'C', label='构建任务理解')
dot.edge('C', 'D', label='制定计划与分配工具')
dot.edge('D', 'E', label='选择并调用工具')
dot.edge('E', 'F', label='获取并分析反馈')
dot.edge('F', 'C', label='更新记忆/继续任务', style='dashed')


# 渲染流程图
dot.render('智能管家流程图', cleanup=False)
'智能管家流程图.png'
