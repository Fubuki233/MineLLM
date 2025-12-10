import matplotlib.pyplot as plt

# 设置全局字体
plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']  # 支持中文
plt.rcParams['axes.unicode_minus'] = False

# 创建图 1: 模块正确性 - 饼图
def plot_module_correctness():
    labels = ['通过', '未通过']
    sizes = [12, 0]
    colors = ['#4CAF50', '#FF5722']

    plt.figure(figsize=(5, 5))
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.0f%%', startangle=90)
    plt.title('模块正确性')
    plt.axis('equal')
    plt.savefig('模块正确性.png')
    plt.close()

# 创建图 2: 集成测试 - 指令执行成功/失败情况 - 条形图
def plot_instruction_execution():
    passed = 28
    failed = 33 - passed

    plt.figure(figsize=(6, 4))
    plt.barh(['指令执行'], [passed], color='#4CAF50', label='成功')
    plt.barh(['指令执行'], [failed], left=[passed], color='#FF5722', label='失败')
    plt.title('集成测试 - 指令执行情况')
    plt.xlabel('次数')
    plt.legend()
    plt.savefig('指令执行情况.png')
    plt.close()

# 创建图 3: 响应时间测试 - 折线图（示例数据）
def plot_response_time():
    tasks = [
        '任务1', '任务2', '任务3', '任务4',
        '任务5', '任务6', '任务7', '任务8',
        '任务9', '任务10', '任务11', '任务12',
        '任务13', '任务14'
    ]
    times = [
        2.3, 1.8, 3.1, 2.7,
        2.5, 3.0, 1.9, 2.8,
        3.2, 2.4, 1.7, 3.3,
        2.6, 2.1
    ]

    plt.figure(figsize=(6, 4))
    plt.plot(tasks, times, marker='o', color='#2196F3')
    plt.title('响应时间测试')
    plt.ylabel('响应时间 (秒)')
    plt.grid(True)
    plt.savefig('响应时间测试.png')
    plt.close()

# 创建图 4: 任务完成率 - 堆叠柱状图
def plot_task_completion():
    completed = 16
    failed = 18 - completed

    plt.figure(figsize=(6, 4))
    plt.bar(['任务完成情况'], [completed], color='#4CAF50', label='成功')
    plt.bar(['任务完成情况'], [failed], bottom=[completed], color='#FF5722', label='失败')
    plt.title('任务完成率')
    plt.ylabel('任务数量')
    plt.legend()
    plt.savefig('任务完成率.png')
    plt.close()

# 执行所有绘图函数
plot_module_correctness()
plot_instruction_execution()
plot_response_time()
plot_task_completion()

print("所有图像已保存到当前目录。")
