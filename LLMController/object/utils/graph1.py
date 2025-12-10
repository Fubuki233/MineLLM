from graphviz import Digraph

dot = Digraph(comment='智能体框架流程图', format='png')
dot.attr(rankdir='TB', size='8,10')  # 从上到下排列
dot.attr(dpi='300') 
dot.attr('node', fontname='Noto Sans CJK SC')
dot.attr('edge', fontname='Noto Sans CJK SC')
dot.attr(fontname='Noto Sans CJK SC')
dot.attr(ranksep='1')
dot.attr(nodesep='1')
# 节点
dot.node('A', '用户指令获取模块')
dot.node('B', '大语言模型+记忆流\n分析用户需求')
dot.node('C', '任务规划\n工具流调度')
dot.node('D', '环境感知与交互')
dot.node('E', '工具调用')
dot.node('F', '任务执行结果反馈')
dot.node('G', '记忆流更新')
dot.node('H', '本地知识库/云端知识库')

dot.edge('A', 'B', label='输入指令')
dot.edge('B', 'C', label='需求分析')
dot.edge('C', 'D', label='任务分解')
dot.edge('D', 'E', label='调用工具')
dot.edge('E', 'F', label='执行结果')
dot.edge('F', 'G', label='结果总结(任务完成)')
dot.edge('F', 'B', label='结果总结(任务未完成)')
dot.edge('G', 'B', label='记忆更新')
dot.edge('C', 'H', label='知识检索', style='dashed')
dot.edge('B', 'H', label='知识检索', style='dashed')
dot.edge('H', 'B', label='知识注入', style='dashed')

# 输出图片并自动打开
dot.attr('node', fontname='Noto Sans CJK SC')
dot.attr('edge', fontname='Noto Sans CJK SC')
dot.attr(fontname='Noto Sans CJK SC')
dot.render('agent_framework_flowchart', format='png', view=False)
print("流程图已保存为 agent_framework_flowchart.png")