from graphviz import Digraph

dot = Digraph(comment='云端物模型通信流程')
dot.attr(rankdir='LR')
dot.attr(size="8,5")
dot.attr(ratio="compress")
dot.attr('node', fontsize='16', width='0.7', height='0.4', margin='0.05')
dot.attr(dpi='300')
dot.attr(splines='ortho')  # 让连线弯折

# 分层布局：上-云端，中-虚拟环境，下-本地设备
with dot.subgraph() as s:
    s.attr(rank='same')
    s.node('Agent', '智能体框架（云端）', shape='box', style='filled', fillcolor='lightgreen')
    s.node('MQTT', 'MQTT服务器（云端）', shape='box', style='filled', fillcolor='lightblue')
    s.node('RCON', 'RCON服务器', shape='box', style='filled', fillcolor='lightgray')

dot.node('VEnv', '虚拟环境服务器（mohist）', shape='box', style='filled', fillcolor='lightyellow')

with dot.subgraph() as s:
    s.attr(rank='same')
    s.node('LocalAgent', '边缘智能体（虚拟人物）', shape='box', style='filled', fillcolor='cyan')
    s.node('Car', '小车设备', shape='box', style='filled', fillcolor='khaki')
    s.node('ESP', '端侧设备（ESP32）', shape='box', style='filled', fillcolor='orange')

dot.node('M1', '物模型对象建立', shape='box', style='filled', fillcolor='cyan')

# 云端链路
dot.edge('Agent', 'MQTT', label='上传物模型定义')
dot.edge('MQTT', 'M1', label='建立对象', style='dashed')

# 云端与虚拟环境
dot.edge('RCON', 'VEnv', label='RCON连接')
dot.edge('VEnv', 'LocalAgent', label='控制虚拟人物')
dot.edge('LocalAgent', 'VEnv', label='状态/动作反馈')

# 智能体与框架直接通信
dot.edge('RCON', 'Agent', label='智能体行为/感知数据')
dot.edge('Agent', 'RCON', label='任务/指令下发')

# MQTT 设备通信路径
dot.edge('ESP', 'MQTT', label='上报传感器数据')
dot.edge('Car', 'MQTT', label='上报状态/传感')
dot.edge('MQTT', 'Car', label='下发控制动作')
dot.edge('MQTT', 'ESP', label='下发控制指令')

# Agent与MQTT交互
dot.edge('MQTT', 'Agent', label='转发设备数据')
dot.edge('Agent', 'MQTT', label='下发设备控制')

dot.render('cloud_iot_flowchart', format='png', cleanup=False)
print(dot.source)