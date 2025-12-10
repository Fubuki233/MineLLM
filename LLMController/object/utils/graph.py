from graphviz import Digraph

dot = Digraph(comment='环境部署与展示流程图', format='png')
dot.attr(rankdir='TB', size='8,10')  # 从上到下排列
dot.attr(dpi='300')
dot.attr('node', fontname='Noto Sans CJK SC')
dot.attr('edge', fontname='Noto Sans CJK SC')
dot.attr(fontname='Noto Sans CJK SC')
dot.attr(ranksep='1')
dot.attr(nodesep='1')
# 节点
dot.node('A', '云端环境\n（智能体框架、虚拟环境服务器、MQTT服务器）')
dot.node('B', '边缘端环境\n（本地知识库、边缘大模型）')
dot.node('C', '端侧环境\n（虚拟环境客户端、ESP32等现实设备）')
dot.node('D', '用户指令/任务')
dot.node('E', '虚拟人物/现实设备执行')
dot.node('F', '任务执行结果展示')

# 边
dot.edge('D', 'A', label='指令输入/任务下发')
dot.edge('A', 'B', label='知识检索/模型推理')
dot.edge('A', 'C', label='指令分发/环境交互')
dot.edge('B', 'A', label='知识反馈')
dot.edge('C', 'E', label='执行动作')
dot.edge('E', 'F', label='结果展示')
dot.edge('F', 'D', label='用户反馈', style='dashed')

dot.render('env_deploy_flowchart', format='png', view=False)
print("流程图已保存为 env_deploy_flowchart.png")